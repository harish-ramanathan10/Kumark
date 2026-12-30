"""Kumark web server: JSON API + the web app on http://127.0.0.1:8000.

Uses only Python's standard library HTTP server. Only this laptop can use it
unless "Other computers on this Wi-Fi" is on in Settings; then computers on the
same private network can too (never public internet addresses). New accounts
can only be made on this laptop.
"""
from __future__ import annotations

import csv
import io
import ipaddress
import json
import socket
import mimetypes
import re
import sys
import threading
import time
import traceback
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

from . import ai, auth, awake, config, db, devices, insights, samples, scanflow, setup, stacks, students, submissions

ROUTES: list[tuple[str, re.Pattern, callable]] = []
PORT = 8000
_FAILS: dict[str, list[float]] = {}  # recent wrong passwords by computer
_FAILS_LOCK = threading.Lock()


def _ip(addr: str):
    try:
        ip = ipaddress.ip_address(addr.split("%")[0])
    except ValueError:
        return None
    return ip.ipv4_mapped if getattr(ip, "ipv4_mapped", None) else ip


def is_local(addr: str) -> bool:
    ip = _ip(addr)
    return bool(ip and ip.is_loopback)


def is_private(addr: str) -> bool:
    """A computer on the same home or office network (192.168.x.x, 10.x.x.x and so on), not the internet."""
    ip = _ip(addr)
    return bool(ip and (ip.is_private or ip.is_link_local) and not ip.is_loopback and not ip.is_unspecified)


def lan_address() -> str:
    """This laptop's address on the local network, such as 192.168.1.23."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sk:
            sk.connect(("10.255.255.255", 1))  # picks the network card; nothing is sent
            ip = sk.getsockname()[0]
        return ip if is_private(ip) else ""
    except OSError:
        return ""


def _host_names() -> set[str]:
    names = {"127.0.0.1", "localhost", "::1", ""}
    try:
        h = socket.gethostname().lower()
        names |= {h, h + ".local", h + ".lan", h + ".home"}
    except OSError:
        pass
    return names
PUBLIC = {"/api/auth/status", "/api/auth/signin", "/api/auth/signup", "/api/auth/signout"}
MAX_BODY = 80 * 1024 * 1024


def route(method: str, pattern: str):
    rx = re.compile("^" + re.sub(r"\{(\w+)\}", r"(?P<\1>[^/]+)", pattern) + "$")

    def deco(fn):
        ROUTES.append((method, rx, fn))
        return fn
    return deco


class ApiError(Exception):
    def __init__(self, message: str, status: int = 400):
        super().__init__(message)
        self.status = status


class Raw:
    def __init__(self, body: bytes, content_type: str, filename: str | None = None, download: bool = False, cache: bool = False):
        self.body, self.content_type, self.filename, self.download, self.cache = body, content_type, filename, download, cache


# ------------------------------------------------------------------ accounts
@route("GET", "/api/auth/status")
def api_auth_status(req):
    acc = auth.account_for(req.cookie(auth.COOKIE))
    return {"signed_in": bool(acc), "account": auth.public(acc), "has_accounts": auth.has_accounts(),
            "can_create": req.local, "centre_name": config.get_settings().centre_name, "version": config.VERSION}


@route("POST", "/api/auth/signup")
def api_auth_signup(req):
    if not req.local:
        raise ApiError("New accounts can only be made on the main laptop", 403)
    b = req.json()
    first_account = not auth.has_accounts()
    centre = str(b.get("centre_name") or "").strip()[:80]
    if first_account and not centre:
        raise ApiError("Enter your centre's name")
    try:
        acc = auth.create_account(b.get("name", ""), b.get("email", ""), b.get("password", ""))
    except auth.AuthError as e:
        raise ApiError(str(e))
    if first_account:
        config.update_settings({"centre_name": centre})
    req.set_session(auth.start_session(acc["id"]))
    return {"signed_in": True, "account": auth.public(acc)}


@route("POST", "/api/auth/signin")
def api_auth_signin(req):
    b = req.json()
    now = time.time()
    with _FAILS_LOCK:
        recent = [t for t in _FAILS.get(req.client, []) if now - t < 600]
        _FAILS[req.client] = recent
    if len(recent) >= 8:
        raise ApiError("Too many wrong passwords. Try again in 10 minutes.", 429)
    try:
        acc, token = auth.sign_in(b.get("email", ""), b.get("password", ""))
    except auth.AuthError as e:
        with _FAILS_LOCK:
            _FAILS.setdefault(req.client, []).append(now)
        raise ApiError(str(e), 400)
    with _FAILS_LOCK:
        _FAILS.pop(req.client, None)
    req.set_session(token)
    return {"signed_in": True, "account": auth.public(acc)}


@route("POST", "/api/auth/signout")
def api_auth_signout(req):
    auth.sign_out(req.cookie(auth.COOKIE))
    req.set_session(None)
    return {"signed_in": False}


@route("GET", "/api/account")
def api_account(req):
    return auth.public(req.account)


@route("POST", "/api/account")
def api_account_save(req):
    try:
        return auth.public(auth.update_account(req.account, req.json()))
    except auth.AuthError as e:
        raise ApiError(str(e))


# ------------------------------------------------------------------ overview & settings
@route("GET", "/api/overview")
def api_overview(req):
    return {**insights.overview(), "recent": submissions.list_all(limit=8), "stacks": stacks.list_all(5), "settings": _settings_out(req)}


def _settings_out(req) -> dict:
    out = config.public_settings()
    out["is_main"] = req.local
    out["scanner_ready"] = devices.scanner_ready()
    out["printer_ready"] = devices.printer_ready()
    ip = lan_address()
    out["lan_url"] = f"http://{ip}:{PORT}" if ip else ""
    return out


@route("GET", "/api/settings")
def api_settings(req):
    return _settings_out(req)


@route("POST", "/api/settings")
def api_settings_save(req):
    body = req.json()
    if "lan_access" in body and not req.local:
        raise ApiError("Turn this on or off on the main laptop", 403)
    if "gemini_api_key_new" in body:
        config.save_api_key(str(body.pop("gemini_api_key_new")).strip())
    config.update_settings(body)
    return _settings_out(req)


@route("POST", "/api/ai/test")
def api_ai_test(req):
    if config.get_settings().ai_provider == "demo":
        return {"ok": True, "answer": 51, "model": "demo", "seconds": 0}
    return ai.test_connection()


@route("GET", "/api/ai/models")
def api_ai_models(req):
    if config.get_settings().ai_provider == "demo" or not config.get_settings().gemini_api_key:
        return {"models": []}
    return {"models": ai.list_models()}


# ------------------------------------------------------------------ students
@route("GET", "/api/students")
def api_students(req):
    return {"students": students.list_all(req.query.get("archived") == "1")}


@route("POST", "/api/students")
def api_student_create(req):
    return students.create(req.json())


@route("POST", "/api/students/check-name")
def api_student_check_name(req):
    b = req.json()
    sid = b.get("id")
    return {"clashes": students.name_clashes(str(b.get("name") or ""), str(b.get("short_name") or ""), int(sid) if sid else None,
                                             str(b.get("subject") or "math"))}


@route("GET", "/api/students/{sid}")
def api_student(req, sid):
    s = students.get(int(sid))
    if not s:
        raise ApiError("Student not found", 404)
    return s


@route("POST", "/api/students/{sid}")
def api_student_update(req, sid):
    return students.update(int(sid), req.json())


@route("POST", "/api/students/{sid}/delete")
def api_student_delete(req, sid):
    students.delete(int(sid))
    return {"ok": True}


# ------------------------------------------------------------------ submissions
@route("GET", "/api/submissions")
def api_subs(req):
    sid = req.query.get("student_id")
    return {"submissions": submissions.list_all(int(sid) if sid and sid.isdigit() else None, req.query.get("q", ""))}


@route("POST", "/api/submissions")
def api_sub_create(req):
    sid = req.query.get("student_id", "")
    if not sid.isdigit():
        raise ApiError("Choose a student first")
    return submissions.create(int(sid), req.raw(), unquote(req.query.get("filename", "worksheet.pdf")))


@route("GET", "/api/submissions/{sid}")
def api_sub(req, sid):
    return submissions.get(int(sid))


@route("POST", "/api/submissions/{sid}/retry")
def api_sub_retry(req, sid):
    submissions.enqueue(int(sid), only_failed=True)
    return submissions.get(int(sid))


@route("POST", "/api/submissions/{sid}/regrade")
def api_sub_regrade(req, sid):
    db.run("UPDATE submission SET level='', first_sheet=NULL, sheet_count=NULL WHERE id=? AND status NOT IN ('queued','grading')", (int(sid),))
    submissions.enqueue(int(sid), only_failed=False)
    return submissions.get(int(sid))


@route("POST", "/api/submissions/{sid}/details")
def api_sub_details(req, sid):
    return submissions.update_details(int(sid), req.json())


@route("POST", "/api/submissions/{sid}/approve")
def api_sub_approve(req, sid):
    return submissions.approve(int(sid), req.json().get("tutor_seconds"), req.account["id"])


@route("POST", "/api/submissions/{sid}/reopen")
def api_sub_reopen(req, sid):
    return submissions.reopen(int(sid))


@route("POST", "/api/submissions/{sid}/corrections")
def api_sub_corr(req, sid):
    submissions.rebuild_corrections(int(sid))
    return submissions.get(int(sid))


@route("POST", "/api/submissions/{sid}/delete")
def api_sub_delete(req, sid):
    submissions.delete(int(sid))
    return {"ok": True}


@route("GET", "/api/review/order")
def api_review_order(req):
    sid = req.query.get("stack")
    return {"items": submissions.review_order(_int(sid, "stack") if sid else None)}


@route("POST", "/api/submissions/{sid}/reviewed")
def api_submission_reviewed(req, sid):
    """Next workbook: this one is reviewed; here's what comes next."""
    sub = submissions.mark_reviewed(int(sid))
    order = submissions.review_order()
    nxt = order[0] if order else None
    same = [o for o in order if sub.get("stack_id") and o["stack_id"] == sub["stack_id"]]
    if same:
        nxt = same[0]  # finish this stack before moving on
    done = bool(sub.get("stack_id")) and not same
    return {"submission": sub, "next": nxt, "stack_done": done, "stack": stacks.get(sub["stack_id"]) if done else None}


@route("POST", "/api/submissions/{sid}/print-marking")
def api_submission_print_marking(req, sid):
    """Approve one uploaded worksheet and print its marking."""
    sid = int(sid)
    sub = submissions.get(sid)
    if sub.get("stack_id"):
        raise ApiError("Print this worksheet's marking from its stack")
    if sub["status"] in ("needs_review", "graded"):
        b = req.json()
        submissions.approve(sid, b.get("tutor_seconds"), req.account["id"])
    elif sub["status"] != "approved":
        raise ApiError("This worksheet hasn't been marked yet")
    path = submissions.rebuild_corrections(sid)
    printed = False
    if devices.printer_ready():
        devices.print_pdfs([path], duplex=config.get_settings().print_mode == "duplex")
        printed = True
    return {"printed": printed, "url": f"/api/submissions/{sid}/corrections.pdf", "submission": submissions.get(sid)}


@route("GET", "/api/submissions/{sid}/corrections.pdf")
def api_sub_corr_pdf(req, sid):
    p = submissions.rebuild_corrections(int(sid))  # always current: marks or settings may have changed
    sub = submissions.get(int(sid))
    name = safe_name(f"Corrections {sub['student_name']} {sub['level'] or ''} {sub['first_sheet'] or ''}.pdf")
    return Raw(p.read_bytes(), "application/pdf", name, download=req.query.get("download") == "1")


def safe_name(name: str) -> str:
    """File names in HTTP headers must be plain ASCII."""
    import unicodedata
    n = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    n = re.sub(r"[^A-Za-z0-9 _.-]", "", n).strip().replace(" ", "_")
    return re.sub(r"_+", "_", n) or "file.pdf"


@route("GET", "/api/submissions/{sid}/original.pdf")
def api_sub_orig(req, sid):
    sub = db.one("SELECT pdf_path, filename FROM submission WHERE id=?", (int(sid),))
    if not sub or not sub["pdf_path"] or not Path(sub["pdf_path"]).exists():
        raise ApiError("Original PDF not found", 404)
    return Raw(Path(sub["pdf_path"]).read_bytes(), "application/pdf", safe_name(sub["filename"] or "worksheet.pdf"))


@route("GET", "/api/pages/{pid}/image.png")
def api_page_image(req, pid):
    p = db.one("SELECT image_path FROM page WHERE id=?", (int(pid),))
    if not p or not Path(p["image_path"]).exists():
        raise ApiError("Page not found", 404)
    w = req.query.get("w")
    if w and w.isdigit() and 16 <= int(w) <= 4000:
        from PIL import Image
        with Image.open(p["image_path"]) as im:
            im.thumbnail((int(w), int(w) * 2))
            buf = io.BytesIO()
            im.save(buf, format="PNG", optimize=False)
            return Raw(buf.getvalue(), "image/png", cache=True)
    return Raw(Path(p["image_path"]).read_bytes(), "image/png", cache=True)


@route("POST", "/api/questions/{qid}")
def api_question(req, qid):
    return submissions.update_question(int(qid), req.json())


@route("GET", "/api/review")
def api_review(req):
    sid = req.query.get("stack")
    return {"items": submissions.review_queue(_int(sid, "stack") if sid else None)}


# ------------------------------------------------------------------ stacks
def _int(v, name="number") -> int:
    try:
        return int(v)
    except (TypeError, ValueError):
        raise ApiError(f"Bad {name}") from None


@route("GET", "/api/stacks")
def api_stacks(req):
    return {"stacks": stacks.list_all()}


@route("POST", "/api/stacks")
def api_stack_create(req):
    return stacks.create(req.account["id"])


@route("GET", "/api/stacks/{sid}")
def api_stack(req, sid):
    return scanflow.with_state(stacks.get(int(sid)))


@route("POST", "/api/stacks/scan")
def api_stack_scan(req):
    """Scan stack: the scanner scans the feeder and reading starts by itself."""
    return scanflow.start(req.account["id"])


@route("POST", "/api/stacks/{sid}/scan-now")
def api_stack_scan_now(req, sid):
    return scanflow.scan_now(int(sid))


@route("POST", "/api/stacks/{sid}/scan-retry")
def api_stack_scan_retry(req, sid):
    return scanflow.retry(int(sid))


@route("POST", "/api/stacks/{sid}/print-marking")
def api_stack_print_marking(req, sid):
    """Approve the whole stack and print its marking."""
    s = config.get_settings()
    b = req.json()
    res = stacks.print_marking(int(sid), req.account["id"], str(b.get("top") or s.load_top), str(b.get("face") or s.load_face))
    files = [{"part": part, "url": f"/api/stacks/{sid}/print/{path.name}"} for part, path in res["files"]]
    return {"printed": res["printed"], "sheets": res["sheets"], "files": files, "stack": stacks.get(int(sid))}


@route("POST", "/api/stacks/{sid}/print-second")
def api_stack_print_second(req, sid):
    s = config.get_settings()
    b = req.json()
    res = stacks.print_second_side(int(sid), str(b.get("top") or s.load_top), str(b.get("face") or s.load_face))
    return {**res, "stack": stacks.get(int(sid))}


@route("GET", "/api/devices")
def api_devices(req):
    return {"scanners": devices.scanners(), "printers": devices.printers(), "default_printer": devices.default_printer(),
            "windows": devices.windows()}


@route("POST", "/api/stacks/{sid}/files")
def api_stack_file(req, sid):
    q = req.query
    return stacks.add_file(int(sid), _int(q.get("part", "1"), "part"), _int(q.get("pass", "0"), "pass"), req.raw(),
                           unquote(q.get("filename", "scan.pdf")))


@route("POST", "/api/stacks/{sid}/parts/{part}/remove")
def api_stack_part_remove(req, sid, part):
    return stacks.remove_part(int(sid), int(part))


@route("POST", "/api/stacks/{sid}/start")
def api_stack_start(req, sid):
    return stacks.start(int(sid))


@route("POST", "/api/stacks/{sid}/assign")
def api_stack_assign(req, sid):
    b = req.json()
    student = b.get("student_id")
    if b.get("new_name"):
        run_id = _int(b.get("run_id"), "pile")
        student = students.create({"name": b["new_name"], "short_name": b.get("short_name", ""),
                                   "subject": stacks.pile_subject(int(sid), run_id)})["id"]
    return stacks.assign(int(sid), _int(b.get("run_id"), "pile"), int(student) if student else None)


@route("POST", "/api/stacks/{sid}/split")
def api_stack_split(req, sid):
    return stacks.split(int(sid), _int(req.json().get("sheet"), "sheet"))


@route("POST", "/api/stacks/{sid}/join")
def api_stack_join(req, sid):
    return stacks.join_previous(int(sid), _int(req.json().get("run_id"), "pile"))


@route("POST", "/api/stacks/{sid}/decide")
def api_stack_decide(req, sid):
    b = req.json()
    return stacks.decide(int(sid), str(b.get("kind")), _int(b.get("sheet"), "sheet"), str(b.get("choice")))


@route("POST", "/api/stacks/{sid}/merge")
def api_stack_merge(req, sid):
    return stacks.merge_package(int(sid), _int(req.json().get("package_id"), "package"))


@route("POST", "/api/stacks/{sid}/printed")
def api_stack_printed(req, sid):
    return stacks.mark_printed(int(sid))


@route("POST", "/api/stacks/{sid}/retry")
def api_stack_retry(req, sid):
    return stacks.start(int(sid))


@route("POST", "/api/stacks/{sid}/delete")
def api_stack_delete(req, sid):
    stacks.delete(int(sid))
    return {"ok": True}


@route("POST", "/api/stacks/{sid}/print")
def api_stack_print(req, sid):
    """Build the print file(s) and say where they are."""
    b = req.json()
    pk = b.get("package_id")
    res = stacks.print_files(int(sid), str(b.get("top") or "first"), str(b.get("face") or "down"),
                             [int(pk)] if pk else None, bool(b.get("finished_only")))
    files = [{"part": part, "url": f"/api/stacks/{sid}/print/{path.name}"} for part, path in res["files"]]
    return {"files": files, "pull_out": res["pull_out"], "sheets": res["sheets"], "mode": config.get_settings().print_mode}


@route("GET", "/api/stacks/{sid}/print/{name}")
def api_stack_print_file(req, sid, name):
    if not re.fullmatch(rf"stack_{int(sid)}[A-Za-z0-9_\-]*\.pdf", name):
        raise ApiError("Not found", 404)
    p = config.dirs()["corrections"] / name
    if not p.exists():
        raise ApiError("That print file has expired. Make it again.", 404)
    return Raw(p.read_bytes(), "application/pdf", safe_name(f"Kumark {name}"), download=req.query.get("download") == "1")


@route("POST", "/api/test-stack")
def api_test_stack(req):
    """A test stack made from your students, scrambled as you choose."""
    b = req.json()
    opts = b.get("options") or {}
    mode = config.get_settings().scanner_mode
    config.update_settings({"test_options": json.dumps(opts)})
    if b.get("action") != "download":  # made through the same steps as a scanned stack
        return scanflow.start(req.account["id"], opts)
    files, notes = scanflow.test_files(opts, mode)  # each pile starts after the student's last scanned sheet
    import zipfile
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for part, pass_no, pdf in files:
            z.writestr(f"test_stack_part{part}" + ("" if pass_no == 0 else f"_pass{pass_no}") + ".pdf", pdf)
        lines = ["Kumark test stack: what to expect", ""]
        for st in notes["students"]:
            lines.append(f"{st['name']}: {st['sheets']}, written \"{st['written']}\"" + (f" ({', '.join(st['mixups'])})" if st["mixups"] else ""))
        z.writestr("answer_key.txt", "\n".join(lines) + "\n")
    return Raw(buf.getvalue(), "application/zip", "Kumark test stack.zip", download=True)


# ------------------------------------------------------------------ setup
@route("GET", "/api/setup/test-sheets.pdf")
def api_setup_sheets(req):
    return Raw(setup.test_sheets_pdf(), "application/pdf", "Kumark_setup_test_sheets.pdf", download=req.query.get("download") == "1")


@route("POST", "/api/setup/scan")
def api_setup_scan(req):
    return setup.save_scan(_int(req.query.get("pass", "0"), "pass"), req.raw())


@route("POST", "/api/setup/scan-device")
def api_setup_scan_device(req):
    """Printer setup: scan the test sheets with the chosen scanner."""
    p = _int(req.json().get("pass", 1), "pass")
    s = config.get_settings()
    if not devices.scanner_ready():
        raise ApiError("Choose a scanner in Settings first")
    if s.scanner_device == devices.DEMO_SCANNER:
        pdf = dict(setup.simulated_scan(s.scanner_mode)).get(p)
    else:
        pdf = devices.scan_feeder(-1, p, s.scanner_mode == "both_sides")
    setup.save_scan(p, pdf)
    return {"ok": True}


@route("POST", "/api/setup/simulate")
def api_setup_simulate(req):
    """Demo mode: scans of the test sheets as the chosen scanner would make them."""
    if config.get_settings().ai_provider != "demo":
        raise ApiError("Only available in demo mode")
    for pass_no, pdf in setup.simulated_scan(config.get_settings().scanner_mode):
        setup.save_scan(pass_no, pdf)
    return setup.check()


@route("POST", "/api/setup/check")
def api_setup_check(req):
    return setup.check()


@route("POST", "/api/setup/confirm")
def api_setup_confirm(req):
    return setup.confirm()


@route("GET", "/api/setup/pages/{name}")
def api_setup_page(req, name):
    try:
        p = setup.page_image(name)
    except setup.SetupError as e:
        raise ApiError(str(e), 404)
    return Raw(p.read_bytes(), "image/png")


@route("POST", "/api/setup/marks")
def api_setup_marks(req):
    b = req.json()
    attempt = 2 if str(b.get("attempt")) == "2" else 1
    files = setup.overlay(attempt)
    s = config.get_settings()
    printed = False
    if devices.printer_ready():  # straight to the printer: both sides, or the side asked for
        if s.print_mode == "duplex":
            devices.print_pdfs([path for _, path in files], duplex=True)
            printed = True
        else:
            side = "second" if b.get("side") == "second" else "first"
            devices.print_pdfs([path for part, path in files if part == side], duplex=False)
            printed = side
    return {"files": [{"part": part, "url": f"/api/setup/marks/{path.name}"} for part, path in files], "mode": s.print_mode, "printed": printed}


@route("GET", "/api/setup/marks/{name}")
def api_setup_marks_file(req, name):
    if not re.fullmatch(r"test_marks_try[12](_first|_second)?\.pdf", name):
        raise ApiError("Not found", 404)
    p = config.DATA / "setup" / name
    if not p.exists():
        raise ApiError("Make the test marks again.", 404)
    return Raw(p.read_bytes(), "application/pdf", safe_name(f"Kumark {name}"))


@route("POST", "/api/setup/answer")
def api_setup_answer(req):
    out = setup.answer(req.json())
    out["settings"] = _settings_out(req)  # with scanner_ready / printer_ready, so the page never goes stale
    return out


@route("POST", "/api/setup/reset")
def api_setup_reset(req):
    config.update_settings({"setup_done": False, "print_reverse": False, "print_swap_faces": False, "print_rotate_first": False,
                            "print_rotate_second": False, "print_simplex_second_reverse": False, "offset_first_x_mm": 0,
                            "offset_first_y_mm": 0, "offset_second_x_mm": 0, "offset_second_y_mm": 0})
    return _settings_out(req)


# ------------------------------------------------------------------ samples & export
@route("GET", "/api/sample.pdf")
def api_sample(req):
    qy = req.query
    level = ai.clean_level(qy.get("level", "C")) or "C"
    first = int(qy["first"]) if qy.get("first", "").isdigit() else 131
    count = max(1, min(4, int(qy["count"]) if qy.get("count", "").isdigit() else 1))
    pdf = samples.make_pdf(qy.get("name", "Sample Student")[:40], level, first, count, seed=int(time.time()))
    return Raw(pdf, "application/pdf", f"kumark_sample_{level}{first}.pdf", download=True)


def _csv(rows: list[dict], name: str) -> Raw:
    buf = io.StringIO()
    if rows:
        w = csv.DictWriter(buf, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    return Raw(buf.getvalue().encode("utf-8-sig"), "text/csv", name, download=True)


@route("GET", "/api/export/submissions.csv")
def api_export_subs(req):
    rows = db.q("""SELECT s.id, st.name student, s.level, s.first_sheet, s.sheet_count, s.page_count, s.status, s.score, s.max_score,
                          ROUND(100.0*s.score/NULLIF(s.max_score,0),1) percent, datetime(s.created_at,'unixepoch','localtime') uploaded,
                          datetime(s.approved_at,'unixepoch','localtime') approved, s.minutes student_minutes, s.grading_seconds, s.tutor_seconds, s.model
                   FROM submission s JOIN student st ON st.id=s.student_id ORDER BY s.id""")
    return _csv(rows, "kumark_worksheets.csv")


@route("GET", "/api/export/questions.csv")
def api_export_qs(req):
    rows = db.q("""SELECT q.submission_id, st.name student, p.sheet_label, q.number, q.question_text, q.student_answer, q.correct_answer,
                          q.ai_mark, q.mark final_mark, q.confidence, q.skill, q.feedback
                   FROM question q JOIN page p ON p.id=q.page_id JOIN submission s ON s.id=q.submission_id JOIN student st ON st.id=s.student_id
                   ORDER BY q.submission_id, p.page_no, q.position""")
    return _csv(rows, "kumark_questions.csv")


# ------------------------------------------------------------------ plumbing
class Request:
    def __init__(self, handler: "Handler", query: dict):
        self.h, self.query, self._raw = handler, query, None
        self.account: dict | None = None
        self.out_headers: list[tuple[str, str]] = []

    def cookie(self, name: str) -> str | None:
        from http.cookies import CookieError, SimpleCookie
        try:
            c = SimpleCookie(self.h.headers.get("Cookie") or "")
        except CookieError:
            return None
        return c[name].value if name in c else None

    @property
    def client(self) -> str:
        return self.h.client_address[0] if self.h.client_address else ""

    @property
    def local(self) -> bool:
        return is_local(self.client)

    def set_session(self, token: str | None) -> None:
        if token:
            self.out_headers.append(("Set-Cookie", f"{auth.COOKIE}={token}; Path=/; HttpOnly; SameSite=Strict; Max-Age={auth.SESSION_DAYS * 86400}"))
        else:
            self.out_headers.append(("Set-Cookie", f"{auth.COOKIE}=; Path=/; HttpOnly; SameSite=Strict; Max-Age=0"))

    def raw(self) -> bytes:
        if self._raw is None:
            n = int(self.h.headers.get("Content-Length") or 0)
            if n > MAX_BODY:
                raise ApiError("Upload too large")
            self._raw = self.h.rfile.read(n) if n else b""
        return self._raw

    def json(self) -> dict:
        raw = self.raw()
        return json.loads(raw.decode("utf-8")) if raw else {}


class Handler(BaseHTTPRequestHandler):
    server_version = "Kumark/2"

    def log_message(self, fmt, *args):
        line = fmt % args
        if " 200 " in line and ("GET /api/submissions/" in line or "GET /api/stacks/" in line or "image.png" in line):
            return
        sys.stderr.write("%s  %s\n" % (time.strftime("%H:%M:%S"), line))

    def do_GET(self):
        self._dispatch("GET")

    def do_POST(self):
        self._dispatch("POST")

    def _dispatch(self, method: str):
        url = urlparse(self.path)
        if not self._client_ok():
            return self._send(403, "Kumark only opens on the main laptop. Turn on Other computers on this Wi-Fi in its Settings.".encode(), "text/plain")
        if not self._host_ok():
            return self._json(403, {"error": "Open Kumark at http://127.0.0.1"})
        if method == "GET" and not url.path.startswith("/api/"):
            return self._static(url.path)
        query = {k: v[-1] for k, v in parse_qs(url.query).items()}
        for m, rx, fn in ROUTES:
            match = rx.match(url.path) if m == method else None
            if not match:
                continue
            req = Request(self, query)
            self._extra = req.out_headers
            try:
                if url.path not in PUBLIC:
                    req.account = auth.account_for(req.cookie(auth.COOKIE))
                    if not req.account:
                        return self._json(401, {"error": "Please sign in", "signed_out": True})
                result = fn(req, **match.groupdict())
                if isinstance(result, Raw):
                    return self._send(200, result.body, result.content_type, result.filename, result.download, result.cache)
                return self._json(200, result)
            except ApiError as e:
                return self._json(e.status, {"error": str(e)})
            except (submissions.SubmissionError, stacks.StackError, setup.SetupError, ai.AIError, devices.DeviceError, ValueError, KeyError) as e:
                return self._json(400, {"error": str(e)})
            except Exception as e:
                traceback.print_exc()
                return self._json(500, {"error": f"Unexpected error: {e}"})
            finally:
                db.close()
        self._json(404, {"error": "Not found"})

    def _client_ok(self) -> bool:
        """This laptop always; other computers only on the same private network, and only when allowed."""
        addr = self.client_address[0] if self.client_address else ""
        return is_local(addr) or (config.get_settings().lan_access and is_private(addr))

    def _host_ok(self) -> bool:
        """Only answer requests addressed to this laptop by name or address (blocks DNS-rebinding tricks)."""
        host = (self.headers.get("Host") or "").strip().lower()
        host = host[1:host.index("]")] if host.startswith("[") and "]" in host else host.rsplit(":", 1)[0]
        if host in ("127.0.0.1", "localhost", "::1", ""):
            return True
        if not config.get_settings().lan_access:
            return False
        return host in _host_names() or is_private(host)

    def _static(self, path: str):
        rel = "index.html" if path in ("", "/") else path.lstrip("/")
        f = (config.WEB / rel).resolve()
        if not str(f).startswith(str(config.WEB.resolve())) or not f.is_file():
            f = config.WEB / "index.html"
        self._send(200, f.read_bytes(), mimetypes.guess_type(str(f))[0] or "application/octet-stream")

    def _json(self, status: int, data):
        self._send(status, json.dumps(data, default=str).encode("utf-8"), "application/json")

    def _send(self, status, body: bytes, ctype: str, filename: str | None = None, download: bool = False, cache: bool = False):
        try:
            self.send_response(status)
            self.send_header("Content-Type", ctype + ("; charset=utf-8" if ctype.startswith(("text/", "application/json", "application/javascript")) else ""))
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "private, max-age=86400" if cache else "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "SAMEORIGIN")
            for k, v in getattr(self, "_extra", None) or []:
                self.send_header(k, v)
            self._extra = []
            if filename:
                self.send_header("Content-Disposition", f'{"attachment" if download else "inline"}; filename="{filename}"')
            self.end_headers()
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass


mimetypes.add_type("application/javascript", ".js")
mimetypes.add_type("text/css", ".css")


def serve(port: int = 8000, open_browser: bool = True) -> None:
    global PORT
    PORT = port
    config.ensure_dirs()
    db.connect()
    submissions.resume_interrupted()
    # listen on the network card too, but answer other computers only when Settings allows it
    httpd = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    url = f"http://127.0.0.1:{port}"
    s = config.get_settings()
    lan = f"\n  Other computers on this Wi-Fi: http://{lan_address()}:{port}" if s.lan_access and lan_address() else ""
    awake_on = awake.keep_awake(True)  # the laptop and screen stay on while Kumark runs
    print(f"\n  Kumark {config.VERSION} is running at {url}{lan}\n  AI: {s.ai_provider} ({s.gemini_model}), key {'saved' if s.gemini_api_key else 'not set'}"
          + ("\n  This laptop and its screen stay on while Kumark runs." if awake_on else "")
          + "\n  Keep this window open. Close it to stop Kumark.\n")
    if open_browser:
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        awake.keep_awake(False)


if __name__ == "__main__":
    serve(int(sys.argv[1]) if len(sys.argv) > 1 else 8000)
