"""Reading handwriting: the detail level asked for, and the close second look at answers marked wrong or blank."""
import io
import json

from station import ai, config
from test_speed import PAGE, Reply, gemini  # noqa: F401  (fixture)


def png():
    from PIL import Image, ImageDraw
    im = Image.new("L", (1165, 1654), 255)
    d = ImageDraw.Draw(im)
    d.text((100, 400), "(1)  7 x 8 =   56", fill=0)
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return buf.getvalue()


def question(mark, answer, conf=0.9):
    return {"number": "1", "question": "7 x 8", "student_answer": answer, "working": "7 x 8 = 56", "correct_answer": "56",
            "mark": mark, "feedback": "" if mark == 1 else "Wrong. Practise.", "skill": "Multiplication", "confidence": conf,
            "box_2d": [230, 150, 260, 300], "number_box_2d": [235, 80, 255, 110]}


def page_reply(q):
    return Reply(200, {"candidates": [{"content": {"parts": [{"text": json.dumps({**PAGE, "questions": [q]})}]}}]})


def recheck_reply(answer, mark, conf):
    return Reply(200, {"candidates": [{"content": {"parts": [{"text": json.dumps(
        {"answers": [{"item": 1, "student_answer": answer, "mark": mark, "confidence": conf}]})}]}}]})


def test_the_page_is_read_at_the_highest_detail(gemini):
    calls, install = gemini
    install(lambda n, body: page_reply(question(1, "56")))
    ai.grade_page(png(), "", 0)
    img = [p for p in calls["bodies"][0]["contents"][0]["parts"] if "inline_data" in p][0]
    assert img["media_resolution"] == {"level": "MEDIA_RESOLUTION_ULTRA_HIGH"}
    prompt = calls["bodies"][0]["contents"][0]["parts"][0]["text"]
    assert '"=" sign' in prompt and "Only mark an answer blank" in prompt


def test_a_right_answer_gets_no_second_look(gemini):
    calls, install = gemini
    install(lambda n, body: page_reply(question(1, "56")))
    ai.grade_page(png(), "", 0)
    assert calls["n"] == 1


def test_an_answer_over_the_equal_sign_is_found_on_the_second_look(gemini):
    calls, install = gemini
    install(lambda n, body: page_reply(question(0, "6", 0.9)) if n == 1 else recheck_reply("56", 1, 0.95))
    q = ai.grade_page(png(), "", 0)["questions"][0]
    assert calls["n"] == 2 and q["mark"] == 1 and q["student_answer"] == "56" and q["feedback"] == ""
    parts = calls["bodies"][1]["contents"][0]["parts"]
    assert "correct answer: 56" in parts[1]["text"] and "first reading: 6" in parts[1]["text"]
    from PIL import Image
    crop = Image.open(io.BytesIO(__import__("base64").b64decode(parts[2]["inline_data"]["data"])))
    assert crop.width >= 600 and crop.height < 400  # the question's row, not the page


def test_an_unsure_second_look_sends_the_question_to_review(gemini):
    calls, install = gemini
    install(lambda n, body: page_reply(question(0, "", 0.9)) if n == 1 else recheck_reply("56", 1, 0.7))
    q = ai.grade_page(png(), "", 0)["questions"][0]
    assert q["mark"] == 1 and q["confidence"] < config.get_settings().review_threshold


def test_when_the_two_looks_disagree_staff_decide(gemini):
    calls, install = gemini
    install(lambda n, body: page_reply(question(0, "54", 0.95)) if n == 1 else recheck_reply("51", 0, 0.9))
    q = ai.grade_page(png(), "", 0)["questions"][0]
    assert q["mark"] == 0 and q["confidence"] <= 0.6


def test_a_wrong_answer_both_looks_agree_on_stays_wrong(gemini):
    calls, install = gemini
    install(lambda n, body: page_reply(question(0, "54", 0.95)) if n == 1 else recheck_reply("54", 0, 0.95))
    q = ai.grade_page(png(), "", 0)["questions"][0]
    assert q["mark"] == 0 and q["confidence"] == 0.95


def test_a_failed_second_look_keeps_the_first_reading(gemini):
    calls, install = gemini
    install(lambda n, body: page_reply(question(0, "54", 0.95)) if n == 1 else Reply(400, {"error": {"message": "bad"}}))
    q = ai.grade_page(png(), "", 0)["questions"][0]
    assert q["mark"] == 0 and q["student_answer"] == "54"


def test_a_model_without_detail_levels_gets_plain_images(gemini):
    calls, install = gemini
    install(lambda n, body: Reply(400, {"error": {"message": "Unknown field media_resolution"}})
            if any("media_resolution" in p for p in body["contents"][0]["parts"]) else page_reply(question(1, "56")))
    assert ai.grade_page(png(), "", 0)["questions"][0]["mark"] == 1 and calls["n"] == 2


def test_one_page_per_request_by_default():
    assert config.Settings().pages_per_request == 1 and config.Settings().read_dpi == 200
