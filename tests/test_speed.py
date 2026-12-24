"""Reading pages at the same time, and staying safe when Google asks Kumark to slow down."""
import json
import threading
import time

import pytest
from station import ai, config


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
