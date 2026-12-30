"""Gemini integration, with the network replaced by a fake."""
import json

from station import ai, config


class Resp:
    def __init__(self, payload, status=200):
        self.payload, self.status_code, self.text = payload, status, json.dumps(payload)

    def json(self):
        return self.payload


def gemini_reply(obj):
    return Resp({"candidates": [{"content": {"parts": [{"text": json.dumps(obj)}]}, "finishReason": "STOP"}]})


def test_grade_page_request_and_parse(kumark, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "k-123")
    config.update_settings({"ai_provider": "gemini", "gemini_model": "gemini-2.5-flash", "extra_instructions": "Accept 4r2 for 4 R2."})
    seen = {}
    page = {"level": "C", "sheet_number": 131, "side": "a", "time_start": "4:05", "time_end": "4:19", "total_minutes": 0,
            "topic": "Division", "questions": [
        {"number": "1", "question": "23 ÷ 4 =", "student_answer": "5 R3", "working": "4x5=20, 3 left", "correct_answer": "5 R3",
         "mark": 1, "feedback": "", "skill": "Division with remainders", "confidence": 0.97, "box_2d": [100, 300, 160, 500]},
        {"number": "2", "question": "1/4 + 2/4 =", "student_answer": "6/8", "working": "1/4 + 2/4 = 3/4", "correct_answer": "3/4",
         "mark": 0.4, "feedback": "Reduce the fraction.", "skill": "Adding fractions", "confidence": 0.7, "box_2d": [200, 300, 150, 500]},
    ]}

    def fake_post(url, headers, json, timeout):
        seen.update(url=url, headers=headers, body=json)
        return gemini_reply(page)

    monkeypatch.setattr(ai.requests, "post", fake_post)
    res = ai.grade_page(b"\x89PNG", "This is page 1 of 2.", 0)
    assert seen["url"].endswith("/models/gemini-2.5-flash:generateContent")
    assert seen["headers"]["x-goog-api-key"] == "k-123"
    parts = seen["body"]["contents"][0]["parts"]
    assert "Accept 4r2" in parts[0]["text"] and "page 1 of 2" in parts[0]["text"]
    assert parts[1]["inline_data"]["mime_type"] == "image/png"
    gc = seen["body"]["generationConfig"]
    assert gc["responseMimeType"] == "application/json" and "sheet_number" in gc["responseSchema"]["required"]
    assert res["sheet_label"] == "C 131 a" and res["minutes"] == 14
    q1, q2 = res["questions"]
    assert q1["mark"] == 1 and q1["box"] == [100, 300, 160, 500] and q1["feedback"] == ""
    assert q2["mark"] == 0.5  # snapped to a half mark
    assert q2["box"] == []  # invalid box (ymax < ymin) dropped


def test_retries_rate_limit(kumark, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    config.update_settings({"ai_provider": "gemini"})
    calls = []

    def fake_post(url, headers, json, timeout):
        calls.append(1)
        return Resp({"error": {"message": "quota"}}, 429) if len(calls) < 3 else gemini_reply({"ok": True, "answer": 51})

    monkeypatch.setattr(ai.requests, "post", fake_post)
    monkeypatch.setattr(ai.time, "sleep", lambda s: None)
    assert ai.test_connection()["answer"] == 51 and len(calls) == 3


def test_bad_key_message(kumark, monkeypatch):
    import pytest
    monkeypatch.setenv("GEMINI_API_KEY", "bad")
    config.update_settings({"ai_provider": "gemini"})
    monkeypatch.setattr(ai.requests, "post", lambda *a, **k: Resp({"error": {"message": "API key not valid."}}, 400))
    with pytest.raises(ai.AIError, match="API key"):
        ai.test_connection()


def test_no_key(kumark, monkeypatch):
    import pytest
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    config.update_settings({"ai_provider": "gemini"})
    with pytest.raises(ai.AIError, match="No Gemini API key"):
        ai.grade_page(b"x", "", 0)


def test_snap():
    assert [ai.snap_mark(x) for x in (0, 0.2, 0.3, 0.5, 0.74, 0.8, 1, 2, "x")] == [0, 0, 0.5, 0.5, 0.5, 1, 1, 1, 0]


def test_switches_to_available_model(kumark, monkeypatch):
    """A retired model (404) is replaced by the best model the key can use, and remembered."""
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    config.update_settings({"ai_provider": "gemini", "gemini_model": "gemini-2.5-flash"})
    used = []

    def fake_post(url, headers, json, timeout):
        model = url.split("/models/")[1].split(":")[0]
        used.append(model)
        if model == "gemini-2.5-flash":
            return Resp({"error": {"message": "This model models/gemini-2.5-flash is no longer available."}}, 404)
        if model == "gemini-3.8-flash":
            return Resp({"error": {"message": "Quota exceeded ... limit: 0, model: gemini-3.8-flash"}}, 429)
        return gemini_reply({"ok": True, "answer": 51})

    def fake_get(url, headers, params, timeout):
        return Resp({"models": [
            {"name": "models/gemini-2.5-flash", "supportedGenerationMethods": ["generateContent"]},
            {"name": "models/gemini-3.8-flash", "supportedGenerationMethods": ["generateContent"]},
            {"name": "models/gemini-3.5-flash", "supportedGenerationMethods": ["generateContent"]},
            {"name": "models/gemini-3.8-flash-tts", "supportedGenerationMethods": ["generateContent"]},
            {"name": "models/gemini-embedding-2", "supportedGenerationMethods": ["embedContent"]},
        ]})

    monkeypatch.setattr(ai.requests, "post", fake_post)
    monkeypatch.setattr(ai.requests, "get", fake_get)
    r = ai.test_connection()
    assert r["model"] == "gemini-3.5-flash" and r["switched_from"] == "gemini-2.5-flash"
    assert used == ["gemini-2.5-flash", "gemini-3.8-flash", "gemini-3.5-flash"]
    assert config.get_settings().gemini_model == "gemini-3.5-flash"


def test_half_marks_only_for_the_right_value_written_slightly_wrong():
    q = lambda sa, ca, mark=0.5: ai._clean_question({"student_answer": sa, "correct_answer": ca, "mark": mark}, 0)["mark"]
    assert q("3 R4", "3 R3") == 0 and q("3", "3 R3") == 0 and q("3R3", "3 R3") == 0.5  # the value is what counts
    assert q("6/8", "3/4") == 0.5 and q("1 1/2", "3/2") == 0.5 and q("x = -4", "x = 4") == 0 and q("x=-4", "-4") == 0.5
    assert q("4002", "4012") == 0 and q("12 cm", "12") == 0.5  # a missing unit can stay a half mark
    assert q("2x + 3x", "5x") == 0.5  # expressions are left to the AI
    assert q("3 R4", "3 R3", mark=1) == 1  # only half marks are checked
    reading = ai._clean_question({"student_answer": "4", "correct_answer": "5", "mark": 0.5}, 0, "reading")["mark"]
    assert reading == 0.5
    assert ai.math_value("−7") == -7 and ai.math_value("1,200") == 1200 and ai.math_value("5 R0") == 5
