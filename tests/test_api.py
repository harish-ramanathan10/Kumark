"""Every API endpoint over real HTTP, including bad input."""
from http.cookiejar import CookieJar
import json
import socket
import threading
import time
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

import pytest
from station import config, samples, server


@pytest.fixture()
def http(kumark, tmp_path, monkeypatch):
    monkeypatch.setattr(config, "ROOT", tmp_path)  # .env written here, not in the repo
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
    httpd = ThreadingHTTPServer(("127.0.0.1", port), server.Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{port}"
    jar = CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))

    def call(path, body=None, raw=None, ctype="application/json", expect=200, headers=None):
        data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
        h = {"Content-Type": ctype} if data is not None else {}
        h.update(headers or {})
        req = urllib.request.Request(base + path, data=data, method="POST" if data is not None else "GET", headers=h)
        try:
            with opener.open(req, timeout=60) as r:
                status, payload, headers = r.status, r.read(), r.headers
        except urllib.error.HTTPError as e:
            status, payload, headers = e.code, e.read(), e.headers
        assert status == expect, (path, status, payload[:300])
        if headers.get("Content-Type", "").startswith("application/json"):
            return json.loads(payload)
        return payload, headers
    call.jar = jar
    yield call
    httpd.shutdown()


def test_sign_in_is_required(http):
    st = http("/api/auth/status")
    assert st == {**st, "signed_in": False, "has_accounts": False}
    for path in ("/api/overview", "/api/settings", "/api/students", "/api/submissions", "/api/review", "/api/export/questions.csv", "/api/pages/1/image.png"):
        assert http(path, expect=401)["signed_out"]
    http("/api/students", {"name": "X"}, expect=401)
    http("/api/auth/signup", {"name": "Richa", "email": "bad", "password": "password123", "centre_name": "North Centre"}, expect=400)
    http("/api/auth/signup", {"name": "Richa Arora", "email": "richa@example.com", "password": "password123"}, expect=400)  # first account names the centre
    r = http("/api/auth/signup", {"name": "Richa Arora", "email": "richa@example.com", "password": "password123", "centre_name": "North Centre"})
    assert http("/api/auth/status")["centre_name"] == "North Centre"
    assert r["signed_in"] and r["account"]["initials"] == "RA"
    cookie = next(c for c in http.jar if c.name == "kumark_session")
    assert cookie.expires and cookie.expires - time.time() > 29 * 86400  # stays signed in
    assert http("/api/overview")["worksheets"] == 0
    assert http("/api/account")["email"] == "richa@example.com"
    assert http("/api/auth/status")["signed_in"]
    # later instructors don't need to name the centre
    http("/api/auth/signout", {})
    http("/api/auth/signup", {"name": "Second Instructor", "email": "two@example.com", "password": "password456"})
    assert http("/api/auth/status")["centre_name"] == "North Centre"
    http("/api/auth/signout", {})
    http("/api/overview", expect=401)
    http("/api/auth/signin", {"email": "richa@example.com", "password": "nope"}, expect=400)
    http("/api/auth/signin", {"email": "richa@example.com", "password": "password123"})
    assert http("/api/overview")["worksheets"] == 0
    # requests addressed to another host name are refused (DNS rebinding)
    http("/api/auth/status", headers={"Host": "evil.example:8000"}, expect=403)


def test_every_endpoint(http):
    http("/api/auth/signup", {"name": "Richa Arora", "email": "richa@example.com", "password": "password123", "centre_name": "North Centre"})
    # static app
    html, _ = http("/")
    assert b'id="root"' in html
    js, h = http("/app.js")
    assert "javascript" in h["Content-Type"]
    http("/styles.css")
    http("/api/nope", expect=404)
    # settings
    s = http("/api/settings")
    assert s["ai_provider"] == "demo" and "gemini_key_set" in s
    assert s["overlay_correct"] is False  # off by default
    s = http("/api/settings", {"centre_name": "Kumon of Clarkson", "review_threshold": "0.75", "overlay_correct": True, "bogus": 1})
    assert s["centre_name"] == "Kumon of Clarkson" and s["review_threshold"] == 0.75 and s["overlay_correct"] is True
    s = http("/api/settings", {"gemini_api_key_new": "AIzaTESTKEY12345678"})
    assert s["gemini_key_set"] and s["gemini_key_hint"] == "…5678"
    assert http("/api/ai/test", {})["ok"]
    assert http("/api/ai/models")["models"] == []
    # students
    http("/api/students", {"name": "  "}, expect=400)
    st = http("/api/students", {"name": "Maya P.", "grade": "Grade 3"})
    http("/api/students/9999", expect=404)
    http(f"/api/students/{st['id']}", {"level": "Q9"}, expect=400)
    http("/api/students/9999", {"name": "Nobody"}, expect=400)
    st = http(f"/api/students/{st['id']}", {"notes": "Loves fractions", "next_sheet": "x"})
    assert st["notes"] == "Loves fractions" and st["next_sheet"] == 1
    assert len(http("/api/students")["students"]) == 1
    # upload
    http("/api/submissions?filename=a.pdf", raw=b"%PDF", ctype="application/pdf", expect=400)
    http(f"/api/submissions?student_id={st['id']}", raw=b"not a pdf", ctype="application/pdf", expect=400)
    pdf = samples.make_pdf("Maya P.", "C", 131, 1, seed=2)
    sub = http(f"/api/submissions?student_id={st['id']}&filename=Maya%20%C3%A9t%C3%A9.pdf", raw=pdf, ctype="application/pdf")
    sid = sub["id"]
    for _ in range(200):
        sub = http(f"/api/submissions/{sid}")
        if sub["status"] not in ("queued", "grading"):
            break
        time.sleep(0.15)
    assert sub["status"] in ("graded", "needs_review") and sub["level"] == "C" and sub["first_sheet"] == 131
    assert http("/api/submissions?q=Maya")["submissions"][0]["id"] == sid
    assert http(f"/api/submissions?student_id={st['id']}")["submissions"]
    # pages and questions
    pg = sub["pages"][0]
    img, h = http(f"/api/pages/{pg['id']}/image.png?w=200")
    assert h["Content-Type"] == "image/png" and img[:4] == b"\x89PNG"
    http(f"/api/pages/{pg['id']}/image.png?w=abc")
    http("/api/pages/999999/image.png", expect=404)
    q = pg["questions"][0]
    sub = http(f"/api/questions/{q['id']}", {"mark": 0.5, "feedback": "Show your working"})
    assert next(x for x in sub["pages"][0]["questions"] if x["id"] == q["id"])["mark"] == 0.5
    http("/api/questions/999999", {"mark": 1}, expect=400)
    http(f"/api/submissions/{sid}/details", {"minutes": "abc"}, expect=400)
    sub = http(f"/api/submissions/{sid}/details", {"minutes": "15"})
    assert sub["minutes"] == 15
    assert isinstance(http("/api/review")["items"], list)
    # corrections + downloads (non-ASCII file name must not break headers)
    http(f"/api/submissions/{sid}/corrections", {})
    body, h = http(f"/api/submissions/{sid}/corrections.pdf?download=1")
    assert body[:4] == b"%PDF" and "attachment" in h["Content-Disposition"]
    body, h = http(f"/api/submissions/{sid}/original.pdf")
    assert body[:4] == b"%PDF" and h["Content-Disposition"].isascii()
    # approve, reopen
    sub = http(f"/api/submissions/{sid}/approve", {"tutor_seconds": 42})
    assert sub["status"] == "approved" and sub["approved_by_name"] == "Richa Arora"
    http(f"/api/questions/{q['id']}", {"mark": 1}, expect=400)
    assert http(f"/api/submissions/{sid}/reopen", {})["status"] == "graded"
    # overview, insights, exports, sample
    ov = http("/api/overview")
    assert ov["worksheets"] == 1 and ov["recent"] and ov["to_review"] == 1  # reopened, so back on the list
    csv, h = http("/api/export/submissions.csv")
    assert b"student_minutes" in csv
    http("/api/export/questions.csv")
    sp, h = http("/api/sample.pdf?level=zz&first=x&count=99")
    assert sp[:4] == b"%PDF"
    # delete
    http(f"/api/submissions/{sid}/delete", {})
    http(f"/api/submissions/{sid}", expect=400)
    http(f"/api/students/{st['id']}/delete", {})
    assert http("/api/students")["students"] == []
