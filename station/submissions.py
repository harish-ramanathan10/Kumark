"""A submission is one upload: a student's completed worksheets as one PDF.

uploaded -> grading -> needs_review | graded -> approved   (or failed: retry)

Grading runs on a background thread; the web app polls for progress.
"""
from __future__ import annotations

import json
import shutil
import threading
import time
import traceback
from pathlib import Path

from . import ai, config, corrections, db, pdfio

_jobs: dict[int, threading.Thread] = {}
ACTIVE = ("uploaded", "grading")


class SubmissionError(RuntimeError):
    pass


# ------------------------------------------------------------------ reading
def get(sid: int) -> dict:
    s = db.one("SELECT s.*, st.name student_name, st.level student_level FROM submission s JOIN student st ON st.id=s.student_id WHERE s.id=?", (sid,))
    if not s:
        raise SubmissionError("Worksheet not found")
    s["summary"] = json.loads(s["summary"] or "{}")
    s.pop("sample_truth", None)
    pages = db.q("SELECT id, page_no, width, height, sheet_label, topic, status, score, max_score FROM page WHERE submission_id=? ORDER BY page_no", (sid,))
    qs = db.q("SELECT * FROM question WHERE submission_id=? ORDER BY page_id, position", (sid,))
    by_page: dict[int, list] = {}
    for q in qs:
        q["box"] = json.loads(q["box"] or "[]")
        by_page.setdefault(q["page_id"], []).append(q)
    for p in pages:
        p["questions"] = by_page.get(p["id"], [])
    s["pages"] = pages
    s["pending_review"] = sum(1 for q in qs if q["needs_review"] and q["reviewed_at"] is None)
    s["changed"] = sum(1 for q in qs if q["mark"] != q["ai_mark"])
    s["running"] = sid in _jobs and _jobs[sid].is_alive()
    s["has_corrections"] = (config.dirs()["corrections"] / f"corrections_{sid}.pdf").exists()
    return s


def list_all(status: str = "", student_id: int | None = None, query: str = "", limit: int = 200) -> list[dict]:
    sql = """SELECT s.id, s.student_id, s.level, s.first_sheet, s.sheet_count, s.filename, s.page_count, s.status, s.progress,
                    s.score, s.max_score, s.created_at, s.graded_at, s.approved_at, st.name student_name,
                    (SELECT COUNT(*) FROM question q WHERE q.submission_id=s.id AND q.needs_review=1 AND q.reviewed_at IS NULL) pending_review
             FROM submission s JOIN student st ON st.id=s.student_id WHERE 1=1"""
    args: list = []
    if status:
        sql += " AND s.status=?"
        args.append(status)
    if student_id:
        sql += " AND s.student_id=?"
        args.append(student_id)
    if query:
        sql += " AND (st.name LIKE ? OR s.filename LIKE ? OR s.level LIKE ?)"
        args += [f"%{query}%"] * 3
    sql += " ORDER BY s.id DESC LIMIT ?"
    args.append(limit)
    return db.q(sql, args)


def review_queue() -> list[dict]:
    rows = db.q(
        """SELECT q.*, p.page_no, p.sheet_label, p.width, p.height, s.student_id, st.name student_name
           FROM question q JOIN page p ON p.id=q.page_id JOIN submission s ON s.id=q.submission_id JOIN student st ON st.id=s.student_id
           WHERE q.needs_review=1 AND q.reviewed_at IS NULL AND s.status IN ('needs_review','graded')
           ORDER BY s.id, p.page_no, q.position"""
    )
    for r in rows:
        r["box"] = json.loads(r["box"] or "[]")
    return rows


# ------------------------------------------------------------------ creating
def create(student_id: int, pdf: bytes, filename: str, level: str = "", first_sheet: int | None = None, sheet_count: int | None = None) -> dict:
    st = db.one("SELECT * FROM student WHERE id=?", (student_id,))
    if not st:
        raise SubmissionError("Choose a student first")
    if not pdf.startswith(b"%PDF"):
        raise SubmissionError("That file is not a PDF. Export or scan the worksheets as a PDF and try again.")
    if len(pdf) > 60 * 1024 * 1024:
        raise SubmissionError("That PDF is over 60 MB. Scan at a lower resolution or split it.")
    sid = db.insert("submission", {
        "student_id": student_id, "level": (level or st["level"] or "").upper(), "first_sheet": first_sheet,
        "sheet_count": sheet_count, "filename": filename[:200], "pdf_path": "", "status": "uploaded",
        "message": "Reading the PDF…", "created_at": time.time(), "model": config.get_settings().gemini_model,
    })
    d = config.dirs()
    pdf_path = d["uploads"] / f"worksheets_{sid}.pdf"
    pdf_path.write_bytes(pdf)
    try:
        pages = pdfio.rasterize(pdf_path, d["pages"] / f"sub_{sid}", config.get_settings().page_dpi)
    except pdfio.PdfError as e:
        db.run("DELETE FROM submission WHERE id=?", (sid,))
        pdf_path.unlink(missing_ok=True)
        raise SubmissionError(str(e)) from e
    for i, (path, w, h) in enumerate(pages, start=1):
        db.insert("page", {"submission_id": sid, "page_no": i, "image_path": str(path), "width": w, "height": h})
    db.update("submission", sid, {"pdf_path": str(pdf_path), "page_count": len(pages), "sample_truth": pdfio.sample_truth(pdf_path)})
    db.log_event(sid, "uploaded", pages=len(pages))
    start_grading(sid)
    return get(sid)


def start_grading(sid: int, only_failed: bool = False) -> None:
    if sid in _jobs and _jobs[sid].is_alive():
        raise SubmissionError("This worksheet is already being graded")
    db.update("submission", sid, {"status": "grading", "error": "", "progress": 0, "message": "Starting…"})

    def runner():
        try:
            _grade(sid, only_failed)
        except Exception as e:
            traceback.print_exc()
            db.update("submission", sid, {"status": "failed", "error": str(e), "message": str(e)})
        finally:
            db.close()

    t = threading.Thread(target=runner, daemon=True)
    _jobs[sid] = t
    t.start()


def _context(sub: dict, page_no: int, total: int) -> str:
    bits = [f"This is page {page_no} of {total}."]
    if sub["level"]:
        bits.append(f"The worksheets are Kumon Math Level {sub['level']}")
        if sub["first_sheet"]:
            last = sub["first_sheet"] + (sub["sheet_count"] or 1) - 1
            bits[-1] += f", sheets {sub['first_sheet']}" + (f" to {last}" if last != sub["first_sheet"] else "")
        bits[-1] += "."
    return " ".join(bits)


def _grade(sid: int, only_failed: bool) -> None:
    t0 = time.time()
    s = config.get_settings()
    sub = db.one("SELECT * FROM submission WHERE id=?", (sid,))
    pages = db.q("SELECT * FROM page WHERE submission_id=? ORDER BY page_no", (sid,))
    todo = [p for p in pages if not only_failed or p["status"] != "graded"]
    for n, p in enumerate(todo):
        db.update("submission", sid, {"message": f"Grading page {p['page_no']} of {len(pages)}…", "progress": n / max(1, len(todo))})
        png = Path(p["image_path"]).read_bytes()
        try:
            res = ai.grade_page(png, _context(sub, p["page_no"], len(pages)), p["page_no"] - 1, sub["sample_truth"] or "")
        except ai.AIError:
            db.update("page", p["id"], {"status": "failed"})
            raise
        db.run("DELETE FROM question WHERE page_id=?", (p["id"],))
        for i, q in enumerate(res["questions"]):
            db.insert("question", {
                "page_id": p["id"], "submission_id": sid, "position": i, "number": q["number"],
                "question_text": q["question"], "student_answer": q["student_answer"], "correct_answer": q["correct_answer"],
                "working": q["working"], "mark": q["mark"], "ai_mark": q["mark"], "feedback": q["feedback"],
                "skill": q["skill"], "confidence": q["confidence"], "box": json.dumps(q["box"]),
                "needs_review": int(q["confidence"] < s.review_threshold),
            })
        db.update("page", p["id"], {"sheet_label": res["sheet_label"], "topic": res["topic"], "status": "graded",
                                     "raw": json.dumps(res)[:200000]})
        _rescore_page(p["id"])
    db.update("submission", sid, {"message": "Writing feedback…", "progress": 0.95})
    _rescore(sid)
    _refresh_summary(sid)
    db.update("submission", sid, {"message": "Building corrections PDF…", "progress": 0.98})
    corrections.build(get(sid))
    pending = db.one("SELECT COUNT(*) n FROM question WHERE submission_id=? AND needs_review=1 AND reviewed_at IS NULL", (sid,))["n"]
    db.update("submission", sid, {"status": "needs_review" if pending else "graded", "progress": 1, "graded_at": time.time(),
                                  "grading_seconds": round(time.time() - t0, 1),
                                  "message": f"{pending} question{'s' if pending != 1 else ''} to check" if pending else "Graded"})
    db.log_event(sid, "graded", seconds=round(time.time() - t0, 1))


def _refresh_summary(sid: int) -> None:
    sub = get(sid)
    try:
        summary = ai.summarize(sub["student_name"], sub["pages"])
    except ai.AIError as e:  # the marks are still valid; keep a plain summary
        summary = {"headline": "Graded", "overall_comment": "", "strengths": [], "focus_areas": [], "next_steps": [], "error": str(e)}
    db.update("submission", sid, {"summary": json.dumps(summary)})


def _rescore_page(page_id: int) -> None:
    r = db.one("SELECT COALESCE(SUM(mark),0) s, COUNT(*) n FROM question WHERE page_id=?", (page_id,))
    db.update("page", page_id, {"score": r["s"], "max_score": r["n"]})


def _rescore(sid: int) -> None:
    for p in db.q("SELECT id FROM page WHERE submission_id=?", (sid,)):
        _rescore_page(p["id"])
    r = db.one("SELECT COALESCE(SUM(mark),0) s, COUNT(*) n FROM question WHERE submission_id=?", (sid,))
    db.update("submission", sid, {"score": r["s"], "max_score": r["n"]})


# ------------------------------------------------------------------ editing
def update_question(qid: int, changes: dict) -> dict:
    q = db.one("SELECT * FROM question WHERE id=?", (qid,))
    if not q:
        raise SubmissionError("Question not found")
    sub = db.one("SELECT status FROM submission WHERE id=?", (q["submission_id"],))
    if sub["status"] in ACTIVE:
        raise SubmissionError("Wait for grading to finish")
    upd = {"reviewed_at": time.time()}
    if "mark" in changes:
        upd["mark"] = ai.snap_mark(changes["mark"])
    for k in ("feedback", "correct_answer", "student_answer"):
        if k in changes:
            upd[k] = str(changes[k])[:2000]
    db.update("question", qid, upd)
    _rescore(q["submission_id"])
    pending = db.one("SELECT COUNT(*) n FROM question WHERE submission_id=? AND needs_review=1 AND reviewed_at IS NULL", (q["submission_id"],))["n"]
    if sub["status"] in ("needs_review", "graded"):
        db.update("submission", q["submission_id"], {"status": "needs_review" if pending else "graded",
                                                     "message": f"{pending} to check" if pending else "Graded"})
    db.log_event(q["submission_id"], "question_edit", question=qid, ai=q["ai_mark"], mark=upd.get("mark", q["mark"]))
    out = db.one("SELECT * FROM question WHERE id=?", (qid,))
    out["box"] = json.loads(out["box"] or "[]")
    return out


def approve(sid: int, tutor_seconds: float | None = None) -> dict:
    sub = get(sid)
    if sub["status"] in ACTIVE or sub["status"] == "failed":
        raise SubmissionError("Only graded worksheets can be approved")
    now = time.time()
    db.run("UPDATE question SET reviewed_at=? WHERE submission_id=? AND reviewed_at IS NULL", (now, sid))
    if sub["changed"]:
        _refresh_summary(sid)
    changes = {"status": "approved", "approved_at": now, "message": "Approved"}
    if tutor_seconds is not None:
        changes["tutor_seconds"] = round(float(tutor_seconds), 1)
    db.update("submission", sid, changes)
    corrections.build(get(sid))
    if sub["first_sheet"] and sub["sheet_count"]:
        nxt = sub["first_sheet"] + sub["sheet_count"]
        db.run("UPDATE student SET next_sheet=? WHERE id=? AND next_sheet<?", (nxt, sub["student_id"], nxt))
    db.log_event(sid, "approved")
    return get(sid)


def reopen(sid: int) -> dict:
    db.update("submission", sid, {"status": "graded", "approved_at": None, "message": "Reopened"})
    return get(sid)


def rebuild_corrections(sid: int) -> Path:
    sub = get(sid)
    if sub["status"] in ACTIVE:
        raise SubmissionError("Wait for grading to finish")
    if sub["changed"]:
        _refresh_summary(sid)
        sub = get(sid)
    return corrections.build(sub)


def delete(sid: int) -> None:
    sub = db.one("SELECT * FROM submission WHERE id=?", (sid,))
    if not sub:
        return
    if sid in _jobs and _jobs[sid].is_alive():
        raise SubmissionError("Wait for grading to finish before deleting")
    db.run("DELETE FROM submission WHERE id=?", (sid,))
    d = config.dirs()
    shutil.rmtree(d["pages"] / f"sub_{sid}", ignore_errors=True)
    for p in (Path(sub["pdf_path"]) if sub["pdf_path"] else None, d["corrections"] / f"corrections_{sid}.pdf"):
        if p:
            p.unlink(missing_ok=True)


def recover_interrupted() -> None:
    db.run("UPDATE submission SET status='failed', error='Grading was interrupted (Kumark was closed). Press Retry.', message='Interrupted' WHERE status IN ('uploaded','grading')")
