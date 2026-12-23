"""Upload sample PDFs, grade (demo AI), review, approve, corrections PDF."""
import io
import shutil
import subprocess

import pytest
from conftest import wait_for
from station import config, db, insights, samples, students, submissions


def test_full_flow(kumark, tmp_path):
    st = students.create({"name": "Maya P."})
    sub = submissions.create(st["id"], samples.make_pdf("Maya P.", "C", 131, 2, seed=3), "maya.pdf")
    assert sub["page_count"] == 4
    sub = wait_for(sub["id"])
    assert sub["status"] in ("graded", "needs_review"), sub["error"]
    # level, sheets and time are read from the pages
    assert sub["level"] == "C" and sub["first_sheet"] == 131 and sub["sheet_count"] == 2
    assert sub["minutes"] and sub["minutes_source"] == "worksheet" and sub["missing"] == []
    assert [p["sheet_label"] for p in sub["pages"]] == ["C 131 a", "C 131 b", "C 132 a", "C 132 b"]
    qs = [q for p in sub["pages"] for q in p["questions"]]
    assert len(qs) == 40 and all(q["mark"] in (0, 0.5, 1) for q in qs) and all(len(q["box"]) == 4 for q in qs)
    for q in qs:
        if q["student_answer"] == q["correct_answer"]:
            assert q["mark"] == 1
        elif q["student_answer"] == "":
            assert q["mark"] == 0
    assert sub["score"] == sum(q["mark"] for q in qs) and sub["max_score"] == 40
    assert sub["has_corrections"]
    q = next(q for q in qs if q["mark"] < 1)
    sub = submissions.update_question(q["id"], {"mark": 1})
    assert sub["changed"] == 1
    sub = submissions.approve(sub["id"], tutor_seconds=90)
    assert sub["status"] == "approved"
    s = students.get(st["id"])
    assert s["level"] == "C" and s["next_sheet"] == 133 and s["stats"]["min_per_sheet"]
    ov = insights.overview()
    assert ov["agreement"] == 97.5 and ov["min_per_sheet"]
    with pytest.raises(submissions.SubmissionError):
        submissions.update_question(q["id"], {"mark": 0})  # locked once approved
    submissions.reopen(sub["id"])
    submissions.update_question(q["id"], {"mark": 0})
    pdf = config.dirs()["corrections"] / f"corrections_{sub['id']}.pdf"
    assert pdf.stat().st_size > 20000
    if shutil.which("pdftoppm"):
        subprocess.run(["pdftoppm", "-r", "50", "-png", str(pdf), str(tmp_path / "c")], check=True)
        assert len(list(tmp_path.glob("c*.png"))) >= 5


def plain_pdf(text="1) 7 x 8 = 56"):
    from reportlab.pdfgen import canvas
    buf = io.BytesIO()
    c = canvas.Canvas(buf)
    c.drawString(100, 700, text)
    c.save()
    return buf.getvalue()


def test_missing_details_are_asked_for(kumark, monkeypatch):
    """When the AI can't read the level, sheet or time, the worksheet asks for them."""
    from station import ai
    monkeypatch.setattr(ai, "grade_page", lambda png, ctx, i, truth="": ai.clean_page(
        {"level": "", "sheet_number": 0, "side": "", "time_start": "", "time_end": "", "total_minutes": 0, "topic": "Times tables",
         "questions": [{"number": "1", "question": "7 x 8 =", "student_answer": "56", "working": "", "correct_answer": "56",
                        "mark": 1, "feedback": "", "skill": "Times tables", "confidence": 0.99, "box_2d": [100, 100, 200, 300]}]}))
    st = students.create({"name": "Liam B.", "level": "A"})
    sub = wait_for(submissions.create(st["id"], plain_pdf(), "liam.pdf")["id"])
    assert sub["missing"] == ["level", "sheet", "minutes"]
    with pytest.raises(submissions.SubmissionError):
        submissions.update_details(sub["id"], {"level": "Q9"})
    sub = submissions.update_details(sub["id"], {"level": "a", "first_sheet": "151", "minutes": "12"})
    assert sub["missing"] == [] and sub["level"] == "A" and sub["minutes_source"] == "tutor"


def test_bad_uploads(kumark):
    st = students.create({"name": "Arjun S."})
    for data in (b"", b"hello", b"%PDF-1.4 broken"):
        with pytest.raises(submissions.SubmissionError):
            submissions.create(st["id"], data, "x.pdf")
    with pytest.raises(submissions.SubmissionError):
        submissions.create(9999, samples.make_pdf(count=1, seed=1), "x.pdf")
    assert not db.q("SELECT * FROM submission")  # nothing half-created


def test_demo_refuses_real_pdf_then_retry(kumark, monkeypatch):
    st = students.create({"name": "Zara A."})
    sub = wait_for(submissions.create(st["id"], plain_pdf(), "real.pdf")["id"])
    assert sub["status"] == "failed" and "Gemini" in sub["error"]
    from station import ai
    monkeypatch.setattr(ai, "grade_page", lambda png, ctx, i, truth="": ai.clean_page(
        {"level": "B", "sheet_number": 12, "side": "a", "time_start": "3:10", "time_end": "3:19", "total_minutes": 0, "topic": "",
         "questions": []}))
    submissions.enqueue(sub["id"], only_failed=True)
    sub = wait_for(sub["id"])
    assert sub["status"] == "graded" and sub["minutes"] == 9 and sub["level"] == "B"


def test_queue_grades_one_at_a_time(kumark):
    st = students.create({"name": "Noah K."})
    ids = [submissions.create(st["id"], samples.make_pdf(count=1, seed=i), f"{i}.pdf")["id"] for i in range(3)]
    states = [submissions.get(i)["status"] for i in ids]
    assert states.count("grading") <= 1
    for i in ids:
        assert wait_for(i)["status"] in ("graded", "needs_review")


def test_delete_student_removes_everything(kumark):
    st = students.create({"name": "Ethan W."})
    sub = wait_for(submissions.create(st["id"], samples.make_pdf(count=1, seed=1), "e.pdf")["id"])
    students.delete(st["id"])
    assert not db.q("SELECT * FROM question") and not db.q("SELECT * FROM page") and not students.list_all()
    assert not (config.dirs()["pages"] / f"sub_{sub['id']}").exists()


def test_minutes_maths():
    from station import ai
    assert ai.minutes_between("4:05", "4:17") == 12
    assert ai.minutes_between("11:50", "12:10") == 20
    assert ai.minutes_between("4:05", "") is None
    assert submissions.total_minutes([{"page_no": 1, "sheet_number": 1, "minutes": 6}, {"page_no": 2, "sheet_number": 1, "minutes": 6},
                                      {"page_no": 3, "sheet_number": 2, "minutes": 8}]) == 14
    assert submissions.total_minutes([{"page_no": 1, "time_start": "4:00", "time_end": ""}, {"page_no": 2, "time_start": "", "time_end": "4:25"}]) == 25


def test_old_database_is_upgraded(tmp_path):
    """A kumark.db made by version 2.0 gets the new columns."""
    import sqlite3
    from station import config, db
    db.close()
    config.reset_for_tests(tmp_path / "old")
    config.ensure_dirs()
    conn = sqlite3.connect(config.DATA / "kumark.db")
    conn.executescript("""CREATE TABLE submission (id INTEGER PRIMARY KEY, student_id INTEGER, pdf_path TEXT, status TEXT, created_at REAL);
                          CREATE TABLE page (id INTEGER PRIMARY KEY, submission_id INTEGER, page_no INTEGER, image_path TEXT);""")
    conn.close()
    db.connect()
    cols = {r["name"] for r in db.q("PRAGMA table_info(page)")}
    assert {"level", "sheet_number", "minutes", "time_start"} <= cols
    db.close()
