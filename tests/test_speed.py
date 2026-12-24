"""Reading pages at the same time, and staying safe when Google asks Kumark to slow down."""
import json
import threading
import time

import pytest
from station import ai, config
from test_api import http  # noqa: F401  (fixture)


class Reply:
    def __init__(self, status, body, headers=None):
        self.status_code, self._body, self.headers = status, body, headers or {}
        self.text = json.dumps(body)

    def json(self):
        return self._body


PAGE = {"level": "C", "sheet_number": 131, "side": "a", "time_start": "", "time_end": "", "total_minutes": 0, "sheet_confidence": 0.9,
        "written_name": "", "own_name": "", "blank": False, "upside_down": False, "grade_table": [], "topic": "Division", "questions": []}


def ok():
    return Reply(200, {"candidates": [{"content": {"parts": [{"text": json.dumps(PAGE)}]}}]})


@pytest.fixture()
def gemini(kumark, monkeypatch):
    config.update_settings({"ai_provider": "gemini", "gemini_model": "gemini-3.1-flash-lite", "ai_parallel": 8})
    config.save_api_key("AIzaTEST")
    monkeypatch.setattr(ai, "_GATE", ai._Gate())
    calls = {"n": 0, "live": 0, "peak": 0, "bodies": []}
    lock = threading.Lock()

    def install(behaviour):
        def post(url, headers=None, json=None, timeout=None):
            with lock:
                calls["n"] += 1
                calls["live"] += 1
                calls["peak"] = max(calls["peak"], calls["live"])
                calls["bodies"].append(json)
                n = calls["n"]
            try:
                return behaviour(n, json)
            finally:
                with lock:
                    calls["live"] -= 1
        monkeypatch.setattr(ai.requests, "post", post)
    return calls, install


def test_pages_are_read_at_the_same_time(gemini):
    calls, install = gemini
    install(lambda n, body: (time.sleep(0.4), ok())[1])
    t0 = time.time()
    out = list(ai.parallel(lambda i: ai.grade_page(b"", "", 0), list(range(20))))
    took = time.time() - t0
    assert len(out) == 20 and not [r for _, r in out if isinstance(r, Exception)]
    assert took < 2.5, took  # one at a time would take 8 s
    assert calls["peak"] == 8


def test_gemini_3_settings(gemini):
    calls, install = gemini
    install(lambda n, body: ok())
    ai.grade_page(b"", "", 0)
    cfg = calls["bodies"][-1]["generationConfig"]
    assert "temperature" not in cfg and cfg["thinkingConfig"] == {"thinkingLevel": "minimal"}
    config.update_settings({"gemini_model": "gemini-3.5-flash"})
    ai.grade_page(b"", "", 0)
    assert calls["bodies"][-1]["generationConfig"]["thinkingConfig"] == {"thinkingLevel": "low"}
    config.update_settings({"gemini_model": "gemini-2.5-flash"})
    ai.grade_page(b"", "", 0)
    cfg = calls["bodies"][-1]["generationConfig"]
    assert cfg["temperature"] == 0 and "thinkingConfig" not in cfg


def test_a_model_without_thinking_levels_still_works(gemini):
    calls, install = gemini
    install(lambda n, body: Reply(400, {"error": {"message": "Thinking level is not supported for this model."}})
            if "thinkingConfig" in body["generationConfig"] else ok())
    assert ai.grade_page(b"", "", 0)["sheet_number"] == 131


def test_rate_limits_slow_everyone_down_and_nothing_is_lost(gemini):
    calls, install = gemini
    limited = {"left": 6}
    lock = threading.Lock()

    def behaviour(n, body):
        with lock:
            hit = limited["left"] > 0
            limited["left"] -= hit
        if hit:
            return Reply(429, {"error": {"message": "Resource exhausted", "details": [
                {"@type": "type.googleapis.com/google.rpc.RetryInfo", "retryDelay": "0.3s"}]}})
        time.sleep(0.05)
        return ok()
    install(behaviour)
    out = list(ai.parallel(lambda i: ai.grade_page(b"", "", 0), list(range(16))))
    assert len(out) == 16 and not [r for _, r in out if isinstance(r, Exception)]
    assert ai._GATE.limit is None or ai._GATE.limit < 8  # fewer at once after being told to slow down


def test_pages_go_up_as_jpeg(gemini):
    import io
    from PIL import Image
    calls, install = gemini
    install(lambda n, body: ok())
    buf = io.BytesIO()
    Image.new("L", (1275, 1650), 255).save(buf, "PNG")
    ai.grade_page(buf.getvalue(), "", 0)
    part = calls["bodies"][-1]["contents"][0]["parts"][1]["inline_data"]
    assert part["mime_type"] == "image/jpeg"


def pages_reply(n, order=None):
    order = order or list(range(1, n + 1))
    pages = [{**PAGE, "image": k, "sheet_number": 130 + k} for k in order]
    return Reply(200, {"candidates": [{"content": {"parts": [{"text": json.dumps({"pages": pages})}]}}]})


def test_two_pages_go_in_one_request(gemini):
    calls, install = gemini
    install(lambda n, body: pages_reply(2, order=[2, 1]))  # answered out of order
    out = ai.grade_pages([{"png": b""}, {"png": b""}])
    assert calls["n"] == 1 and [p["sheet_number"] for p in out] == [131, 132]
    parts = calls["bodies"][0]["contents"][0]["parts"]
    assert [p.get("text") for p in parts[1:] if "text" in p] == ["Page 1:", "Page 2:"]
    assert sum("inline_data" in p for p in parts) == 2
    assert calls["bodies"][0]["generationConfig"]["responseSchema"]["properties"]["pages"]["maxItems"] == 2


def test_an_answer_that_doesnt_line_up_is_read_again_one_page_at_a_time(gemini):
    calls, install = gemini
    install(lambda n, body: pages_reply(1) if n == 1 else ok())  # one page back for two sent
    out = ai.grade_pages([{"png": b""}, {"png": b""}])
    assert calls["n"] == 3 and len(out) == 2 and all(p["sheet_number"] == 131 for p in out)


def test_a_rejected_key_is_not_retried_page_by_page(gemini):
    calls, install = gemini
    install(lambda n, body: Reply(403, {"error": {"message": "API key not valid."}}))
    with pytest.raises(ai.AIError):
        ai.grade_pages([{"png": b""}, {"png": b""}])
    assert calls["n"] == 1


def booklet(i):
    return (f"Student{i} X", [{"sheet_label": "C 131 a", "topic": "Division", "questions": [
        {"number": "1", "question_text": "18 ÷ 3", "student_answer": "6", "correct_answer": "6", "mark": 1, "skill": "Division"}]}])


def summaries_reply(nums):
    s = [{"booklet": k, "headline": f"Booklet {k}", "overall_comment": "c", "strengths": [], "focus_areas": [], "next_steps": []} for k in nums]
    return Reply(200, {"candidates": [{"content": {"parts": [{"text": json.dumps({"summaries": s})}]}}]})


def test_a_stack_gets_its_summaries_in_one_request(gemini):
    calls, install = gemini
    install(lambda n, body: summaries_reply([3, 1, 2, 4, 5, 6, 7, 8, 9, 10]))
    out = ai.summarize_many([booklet(i) for i in range(10)])
    assert calls["n"] == 1 and [o["headline"] for o in out] == [f"Booklet {k}" for k in range(1, 11)]
    text = calls["bodies"][0]["contents"][0]["parts"][0]["text"]
    assert "third person" in text and '"student": "Student0"' in text


def test_a_summary_left_out_gets_its_own_request(gemini):
    calls, install = gemini
    single = Reply(200, {"candidates": [{"content": {"parts": [{"text": json.dumps(
        {"headline": "Alone", "overall_comment": "c", "strengths": [], "focus_areas": [], "next_steps": []})}]}}]})
    install(lambda n, body: summaries_reply([1, 2]) if n == 1 else single)
    out = ai.summarize_many([booklet(i) for i in range(3)])
    assert calls["n"] == 2 and [o["headline"] for o in out] == ["Booklet 1", "Booklet 2", "Alone"]


def test_a_stack_sends_half_the_page_requests_and_one_summary_request(http, monkeypatch):
    from test_stacks import PILES, signin, students, upload, wait
    from station import samples, stacks
    groups, summaries = [], []
    real_pages, real_many = ai.grade_pages, ai.summarize_many
    monkeypatch.setattr(ai, "grade_pages", lambda items, ctx="": (groups.append([json.loads(i["page_truth"]) for i in items]), real_pages(items, ctx))[1])
    monkeypatch.setattr(ai, "summarize_many", lambda b: (summaries.append(len(b)), real_many(b))[1])
    signin(http)
    students(http)
    http("/api/settings", {"scanner_mode": "both_sides"})
    sid = upload(http, samples.stack_pdfs(PILES, "both_sides", seed=3))
    http(f"/api/stacks/{sid}/start", {})
    s = wait(http, sid)
    assert s["status"] == "review" and s["counts"]["packages"] == 4
    assert len(groups) == 8 and all(len(g) == 2 for g in groups)  # 16 pages, 8 requests
    # on a two-sided scan each request is one sheet: its front and its back
    assert all(g[0].get("sheet_number") == g[1].get("sheet_number") for g in groups if not g[0].get("blank"))
    assert summaries == [4]


def test_a_model_that_refuses_several_pages_gets_one_at_a_time(gemini, monkeypatch):
    calls, install = gemini
    monkeypatch.setattr(ai, "_ONE_AT_A_TIME", __import__("threading").Event())
    install(lambda n, body: Reply(400, {"error": {"message": "Invalid schema: maxItems"}})
            if len(body["contents"][0]["parts"]) > 2 else ok())
    assert len(ai.grade_pages([{"png": b""}, {"png": b""}])) == 2 and calls["n"] == 3
    assert len(ai.grade_pages([{"png": b""}, {"png": b""}])) == 2 and calls["n"] == 5  # no more pairs tried
