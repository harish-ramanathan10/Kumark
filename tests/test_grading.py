from station.grading import Reading, compare, normalize, route

R = {"equivalent_forms": True, "exact_fraction": True}


def test_normalize_remainders():
    assert normalize("4 R 2") == normalize("4r2") == normalize("4 rem 2") == "4r2"


def test_compare_basic():
    assert compare("9", "9", R)
    assert compare(" 9 =", "9", R)
    assert not compare("8", "9", R)
    assert compare("1,000", "1000", R)


def test_fraction_rules():
    assert compare("3/4", "3/4", R)
    assert not compare("6/8", "3/4", R)  # must be lowest terms
    assert not compare("0.5", "1/2", R)  # form taught on the sheet
    assert compare("0.5", "1/2", {"equivalent_forms": True, "exact_fraction": False})


def test_route():
    ok = Reading(1, "9", 0.97, True, "gemini")
    assert route(ok, 0.05, 0.85) == (False, "")
    assert route(Reading(1, "9", 0.6, True, "gemini"), 0.05, 0.85)[0]
    assert route(Reading(1, "", 0.9, True, "gemini"), 0.0001, 0.85) == (False, "")
    assert route(Reading(1, "", 0.9, True, "gemini"), 0.05, 0.85)[0]
    assert route(Reading(1, "abc", 0.99, True, "gemini"), 0.05, 0.85)[0]
    assert route(Reading(1, "", 0, False, "none"), 0.05, 0.85)[0]


def test_gemini_request_and_parse(station, monkeypatch):
    """The Gemini call is built correctly and its JSON answer is parsed (no network)."""
    import json
    from station import config, grading
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    config.update_settings({"ai_provider": "gemini", "gemini_model": "gemini-2.5-flash"})
    seen = {}

    class Resp:
        status_code = 200
        text = ""
        def json(self):
            rows = [{"q": 1, "text": "9", "confidence": 0.96, "legible": True}, {"q": 2, "text": "4 R2", "confidence": 0.7, "legible": True}]
            return {"candidates": [{"content": {"parts": [{"text": json.dumps(rows)}]}}]}

    def fake_post(url, headers, json, timeout):
        seen.update(url=url, headers=headers, body=json)
        return Resp()

    monkeypatch.setattr(grading.requests, "post", fake_post)
    out = grading.read_page([{"q": 1, "png": b"a"}, {"q": 2, "png": b"b"}])
    assert seen["url"].endswith("/models/gemini-2.5-flash:generateContent")
    assert seen["headers"]["x-goog-api-key"] == "test-key"
    parts = seen["body"]["contents"][0]["parts"]
    assert parts[1] == {"text": "Question 1:"} and "inline_data" in parts[2]
    assert seen["body"]["generationConfig"]["responseMimeType"] == "application/json"
    assert [(r.q, r.text, r.source) for r in out] == [(1, "9", "gemini"), (2, "4 R2", "gemini")]
    # second time comes from the cache, with no network call
    seen.clear()
    again = grading.read_page([{"q": 1, "png": b"a"}])
    assert again[0].source == "cache" and not seen
