"""Upload sample PDFs, grade (demo AI), review, approve, corrections PDF."""
import io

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
    assert all(len(q["number_box"]) == 4 for q in qs)
    # the student moves on as soon as the worksheet is marked
    s = students.get(st["id"])
    assert s["level"] == "C" and s["next_sheet"] == 133
    # explanations for every lost mark, and a booklet summary of 3-4 sentences
    assert all(q["feedback"] for q in qs if q["mark"] < 1)
    assert 3 <= sub["summary"]["overall_comment"].count(". ") + 1 <= 4
    # each two-page sheet gets the grade circled in its grade box
    assert [sh["label"] for sh in sub["sheets"]] == ["C 131", "C 132"]
    for sh in sub["sheets"]:
        assert sh["grade_from_box"] and len(sh["grade_box"]) == 4 and sh["questions"] == 20
        assert sh["mistakes"] == sum(1 for p in sub["pages"] if p["id"] in sh["page_ids"] for q in p["questions"] if q["mark"] < 1)
    front = next(p for p in sub["pages"] if p["id"] == sub["sheets"][0]["front_page_id"])
    assert front["marks"][0]["kind"] == "circle"
    assert submissions.list_all()[0]["grades"][0]["grade"] == sub["sheets"][0]["grade"]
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
    pdf = submissions.rebuild_corrections(sub["id"])
    from pypdf import PdfReader
    corr, orig = PdfReader(str(pdf)), PdfReader(sub_pdf(sub["id"]))
    assert len(corr.pages) == len(orig.pages) == 4
    for a, b in zip(corr.pages, orig.pages):
        assert (round(float(a.mediabox.width), 2), round(float(a.mediabox.height), 2)) == (round(float(b.mediabox.width), 2), round(float(b.mediabox.height), 2))
        assert a.extract_text().strip() == ""  # symbols only: no text
        assert "/XObject" not in (a.get("/Resources") or {})  # and no images


def sub_pdf(sid):
    return db.one("SELECT pdf_path FROM submission WHERE id=?", (sid,))["pdf_path"]


def test_overlay_rules(kumark):
    from station import corrections
    q = lambda i, m, nb=True: {"id": i, "mark": m, "box": [100 * i, 400, 100 * i + 50, 700], "number_box": [100 * i, 100, 100 * i + 30, 150] if nb else []}
    page = {"width_pt": 612, "height_pt": 792, "questions": [q(1, 1), q(2, 1)]}
    assert [m["kind"] for m in corrections.page_marks(page, False)] == ["page_tick"]
    assert [m["kind"] for m in corrections.page_marks(page, True)] == ["page_tick"]  # always one big tick
    page["questions"] = [q(1, 1), q(2, 0), q(3, 0.5), q(4, 0, nb=False)]
    marks = corrections.page_marks(page, False)
    assert [m["kind"] for m in marks] == ["cross", "triangle", "cross"]
    assert abs(marks[0]["x"] - 0.125) < 1e-9 and abs(marks[0]["y"] - 0.215) < 1e-9  # centred on the question number
    assert marks[2]["x"] < 0.4  # no number found: just left of the answer
    assert [m["kind"] for m in corrections.page_marks(page, True)] == ["tick", "cross", "triangle", "cross"]
    assert corrections.page_marks({"questions": []}, True) == []


def test_student_moves_forward_only(kumark):
    def sub_for(st, level, sheet, count=1):
        sid = db.insert("submission", {"student_id": st["id"], "pdf_path": "", "status": "graded", "level": level,
                                       "first_sheet": sheet, "sheet_count": count, "created_at": 0})
        for i in range(count):
            db.insert("page", {"submission_id": sid, "page_no": i + 1, "image_path": "", "level": level, "sheet_number": sheet + i})
        submissions.advance_student(sid)
        return students.get(st["id"])
    st = students.create({"name": "Ava R."})
    assert (sub_for(st, "C", 131, 2)["level"], students.get(st["id"])["next_sheet"]) == ("C", 133)
    assert students.get(st["id"])["next_sheet"] == 133
    s = sub_for(st, "C", 101)  # older sheet: no change
    assert (s["level"], s["next_sheet"]) == ("C", 133)
    s = sub_for(st, "C", 199, 2)  # end of the level
    assert (s["level"], s["next_sheet"]) == ("D", 1)
    s = sub_for(st, "B", 200)  # lower level never moves them back
    assert (s["level"], s["next_sheet"]) == ("D", 1)
    st2 = students.create({"name": "Kai L.", "level": "2A", "next_sheet": 50})
    s = sub_for(st2, "A", 10)
    assert (s["level"], s["next_sheet"]) == ("A", 11)


def test_accounts(kumark):
    from station import auth
    assert not auth.has_accounts()
    for bad in (("", "a@b.co", "password1"), ("Richa", "nope", "password1"), ("Richa", "r@b.co", "short")):
        with pytest.raises(auth.AuthError):
            auth.create_account(*bad)
    acc = auth.create_account("Richa Arora", "Richa@Example.com", "correct horse")
    assert acc["email"] == "richa@example.com" and "correct" not in acc["pw_hash"]
    with pytest.raises(auth.AuthError):
        auth.create_account("Someone", "richa@example.com", "another one")
    with pytest.raises(auth.AuthError):
        auth.sign_in("richa@example.com", "wrong password")
    acc, token = auth.sign_in("RICHA@example.com", "correct horse")
    assert auth.account_for(token)["id"] == acc["id"]
    assert auth.account_for("made-up") is None and auth.account_for(None) is None
    assert not db.q("SELECT * FROM session WHERE token_hash=?", (token,))  # only a hash is stored
    _, other = auth.sign_in("richa@example.com", "correct horse")
    me = auth.account_for(token)
    with pytest.raises(auth.AuthError):
        auth.update_account(me, {"current_password": "nope", "new_password": "brand new pass"})
    auth.update_account(me, {"current_password": "correct horse", "new_password": "brand new pass", "name": "Richa A."})
    assert auth.account_for(other) is None and auth.account_for(token)["name"] == "Richa A."  # other browser signed out
    auth.sign_out(token)
    assert auth.account_for(token) is None
    db.run("UPDATE session SET expires_at=0")
    _, t3 = auth.sign_in("richa@example.com", "brand new pass")
    db.run("UPDATE session SET expires_at=1")
    assert auth.account_for(t3) is None  # expired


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
    monkeypatch.setattr(ai, "grade_page", lambda png, ctx, i, truth="", page_truth="": ai.clean_page(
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
    monkeypatch.setattr(ai, "grade_page", lambda png, ctx, i, truth="", page_truth="": ai.clean_page(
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
                          CREATE TABLE page (id INTEGER PRIMARY KEY, submission_id INTEGER, page_no INTEGER, image_path TEXT);
                          CREATE TABLE question (id INTEGER PRIMARY KEY, page_id INTEGER, submission_id INTEGER, position INTEGER,
                                                 number TEXT, mark REAL, ai_mark REAL);""")
    conn.close()
    db.connect()
    cols = {r["name"] for r in db.q("PRAGMA table_info(page)")}
    assert {"level", "sheet_number", "minutes", "time_start", "width_pt", "height_pt"} <= cols
    assert "number_box" in {r["name"] for r in db.q("PRAGMA table_info(question)")}
    db.close()


def band(label, lo, hi, pct=-1, box=None):
    return {"label": label, "points": None, "mistakes_min": lo, "mistakes_max": hi, "percent_min": pct, "box": box or []}


def test_grade_bands():
    from station import grades
    # newer short sheet: 100% 0 | ~90% — | ~80% 1 | ~70% 2 | 69%~ 3~
    new = grades.clean_table([{"label": "100%", "points": 0, "mistakes_min": 0, "mistakes_max": 0, "percent_min": 100, "box_2d": [100, 100, 150, 200]},
                              {"label": "~90%", "points": 0, "mistakes_min": -1, "mistakes_max": -1, "percent_min": 90, "box_2d": [100, 200, 150, 300]},
                              {"label": "~80%", "points": 0, "mistakes_min": 1, "mistakes_max": 1, "percent_min": 80, "box_2d": [100, 300, 150, 400]},
                              {"label": "~70%", "points": 0, "mistakes_min": 2, "mistakes_max": 2, "percent_min": 70, "box_2d": [100, 400, 150, 500]},
                              {"label": "69%~", "points": 0, "mistakes_min": 3, "mistakes_max": -1, "percent_min": 69, "box_2d": [100, 500, 150, 600]},
                              {"label": "(mistakes)", "points": 0, "mistakes_min": -1, "mistakes_max": -1, "percent_min": -1, "box_2d": []}])
    assert [b["label"] for b in new] == ["100%", "~90%", "~80%", "~70%", "69%~"]  # row header dropped
    assert [b["points"] for b in new] == [10, 9, 8, 7, 6]
    pick = lambda bands, m, t=10: grades.choose(bands, m, t)[0]["label"]
    assert [pick(new, m) for m in (0, 1, 2, 3, 9)] == ["100%", "~80%", "~70%", "69%~", "69%~"]  # "—" is skipped
    # older sheet: A ~90% 1~3 | B 4~9 | C 10~16 | D 17~32
    old = [band("A", 1, 3), band("B", 4, 9), band("C", 10, 16), band("D", 17, 32)]
    assert [pick(old, m, 32) for m in (0, 2, 4, 16, 17, 40)] == ["A", "A", "B", "C", "D", "D"]
    # only percentages printed
    pc = [band("100%", -1, -1, 100), band("90%", -1, -1, 90), band("80%", -1, -1, 80), band("69%~", -1, -1, 0)]
    assert [pick(pc, m, 20) for m in (0, 2, 3, 10)] == ["100%", "90%", "80%", "69%~"]
    assert grades.choose([], 1, 10) == (None, None)


def test_sheets_and_grade_circle(kumark):
    from station import corrections, grades
    q = lambda i, m: {"id": i, "mark": m, "box": [], "number_box": [100, 100, 130, 150]}
    table = [band("100%", 0, 0, 100, [100, 100, 150, 200]), band("~90%", 1, 2, 90, [100, 200, 150, 300]), band("69%~", 3, -1, 69, [100, 300, 150, 400])]
    pages = [{"id": 1, "page_no": 1, "level": "C", "sheet_number": 131, "side": "a", "status": "graded", "grade_table": table, "questions": [q(1, 1), q(2, 0)]},
             {"id": 2, "page_no": 2, "level": "C", "sheet_number": 131, "side": "b", "status": "graded", "grade_table": [], "questions": [q(3, 0.5), q(4, 1)]},
             {"id": 3, "page_no": 3, "level": "", "sheet_number": None, "side": "", "status": "graded", "grade_table": [], "questions": [q(5, 1)]}]
    sh = grades.sheets(pages)
    assert [(s["label"], s["mistakes"], s["grade"], s["front_page_id"]) for s in sh] == [("C 131", 2, "~90%", 1), ("Page 3", 0, "100%", 3)]
    assert sh[0]["grade_box"] == [100, 200, 150, 300] and sh[0]["grade_from_box"]
    assert not sh[1]["grade_from_box"] and sh[1]["grade_box"] == []  # fell back to the usual bands
    marks = corrections.page_marks({**pages[0], "grade_circle": sh[0]["grade_box"], "width_pt": 612, "height_pt": 792}, False)
    circle = marks[0]
    assert circle["kind"] == "circle" and abs(circle["x"] - 0.25) < 1e-9 and abs(circle["y"] - 0.125) < 1e-9


def test_only_the_grade_column_is_circled():
    """A box around the whole grade table (or the same box for every column) circles one column, not all five."""
    from station import grades
    labels = ["100%", "~90%", "~80%", "~70%", "69%~"]
    whole = [[300, 140, 380, 540]] * 5
    table = [{"label": l, "box": b} for l, b in zip(labels, whole)]
    b = grades.column_box(table, 1)
    assert b[0] == 300 and b[2] == 380 and 140 < b[1] < b[3] < 540 and (b[3] - b[1]) < 400 / 4
    assert grades.column_box(table, 0)[1] == 140 and grades.column_box(table, 4)[3] == 540
    # good boxes are kept as read; a single one stretched over the table is replaced
    cols = [[300, 140 + 80 * i, 380, 220 + 80 * i] for i in range(5)]
    good = [{"label": l, "box": c} for l, c in zip(labels, cols)]
    assert grades.column_box(good, 2) == cols[2]
    good[3]["box"] = [300, 140, 380, 540]
    assert (lambda x: x[3] - x[1])(grades.column_box(good, 3)) < 120
    assert grades.column_box(good, 9) == [] and grades.column_box([], 0) == []
