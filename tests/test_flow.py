"""Upload a sample PDF, grade it (demo AI), review, approve, corrections PDF."""
import json
import shutil
import subprocess

from conftest import wait_for
from station import config, db, insights, samples, students, submissions


def test_full_flow(kumark, tmp_path):
    st = students.create({"name": "Maya P.", "level": "C", "next_sheet": 131, "grade": "Grade 3"})
    pdf = samples.make_pdf("Maya P.", "C", 131, 2, seed=3)
    sub = submissions.create(st["id"], pdf, "maya.pdf", "C", 131, 2)
    assert sub["page_count"] == 4
    sub = wait_for(sub["id"])
    assert sub["status"] in ("graded", "needs_review"), sub["error"]
    qs = [q for p in sub["pages"] for q in p["questions"]]
    assert len(qs) == 40
    assert all(q["mark"] in (0, 0.5, 1) for q in qs)
    assert all(len(q["box"]) == 4 for q in qs)
    # marks follow what was written
    for q in qs:
        if q["student_answer"] == q["correct_answer"]:
            assert q["mark"] == 1
        elif q["student_answer"] == "":
            assert q["mark"] == 0
    assert sub["max_score"] == 40 and sub["score"] == sum(q["mark"] for q in qs)
    assert sub["summary"]["headline"]
    assert sub["has_corrections"]
    # tutor changes one mark
    q = next(q for q in qs if q["mark"] < 1)
    submissions.update_question(q["id"], {"mark": 1, "feedback": ""})
    sub = submissions.get(sub["id"])
    assert sub["changed"] == 1
    assert sub["score"] == sum(x["mark"] for x in qs) - q["mark"] + 1
    sub = submissions.approve(sub["id"], tutor_seconds=90)
    assert sub["status"] == "approved"
    assert students.get(st["id"])["next_sheet"] == 133
    ov = insights.overview()
    assert ov["approved"] == 1 and ov["agreement"] == round(100 * 39 / 40, 1)
    assert ov["time_saved_pct"] is not None
    pdf_path = config.dirs()["corrections"] / f"corrections_{sub['id']}.pdf"
    assert pdf_path.exists() and pdf_path.stat().st_size > 20000
    if shutil.which("pdftoppm"):
        subprocess.run(["pdftoppm", "-r", "60", "-png", str(pdf_path), str(tmp_path / "corr")], check=True)
        assert len(list(tmp_path.glob("corr*.png"))) >= 5  # summary + fixes + 4 marked pages


def test_rejects_non_pdf(kumark):
    import pytest
    st = students.create({"name": "Arjun S.", "level": "B"})
    with pytest.raises(submissions.SubmissionError):
        submissions.create(st["id"], b"hello", "x.txt")


def test_demo_refuses_real_pdf(kumark):
    """Demo mode cannot grade a non-sample PDF: the submission fails with a clear message."""
    from reportlab.pdfgen import canvas
    import io
    buf = io.BytesIO()
    c = canvas.Canvas(buf)
    c.drawString(100, 700, "1) 7 x 8 = 56")
    c.save()
    st = students.create({"name": "Liam B.", "level": "A"})
    sub = wait_for(submissions.create(st["id"], buf.getvalue(), "real.pdf")["id"])
    assert sub["status"] == "failed" and "Gemini" in sub["error"]


def test_delete(kumark):
    st = students.create({"name": "Zara A.", "level": "C"})
    sub = wait_for(submissions.create(st["id"], samples.make_pdf(count=1, seed=1), "z.pdf")["id"])
    submissions.delete(sub["id"])
    assert not db.q("SELECT * FROM question")
    students.delete(st["id"])
    assert not students.list_all()
