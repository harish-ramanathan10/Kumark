"""A submission is one upload: a student's completed worksheets as one PDF.

queued -> grading -> needs_review | graded -> approved      (failed -> retry)

Uploads go into one queue and are graded one at a time, which keeps Gemini's
free-tier rate limits happy. Level, sheet numbers and the student's time are
read from the pages; anything that can't be read is asked for afterwards.
"""
from __future__ import annotations

import json
import queue
import shutil
import threading
import time
import traceback
from collections import Counter
from pathlib import Path

from . import ai, config, corrections, db, grades, pdfio

ACTIVE = ("queued", "grading")
DONE = ("needs_review", "graded", "approved")
# One queue for all AI work, one job at a time: ("sub", id, only_failed),
# ("stack", id, False) to read and sort a stack, ("summaries", stack id, False).
_queue: "queue.Queue[tuple[str, int, bool]]" = queue.Queue()
_worker: threading.Thread | None = None
_current: tuple[str, int] | None = None
_lock = threading.Lock()


class SubmissionError(RuntimeError):
    pass


# ------------------------------------------------------------------ reading
def _boxes(q: dict) -> dict:
    for k in ("box", "number_box"):
        try:
            v = json.loads(q.get(k) or "[]")
        except (json.JSONDecodeError, TypeError):
            v = []
        q[k] = v if isinstance(v, list) else []
    return q


def _missing(s: dict) -> list[str]:
    if s["status"] not in DONE:
        return []
    out = []
    if not s.get("level"):
        out.append("level")
    if not s.get("first_sheet"):
        out.append("sheet")
    if s.get("minutes") is None:
        out.append("minutes")
    return out


def get(sid: int) -> dict:
    s = db.one("""SELECT s.*, st.name student_name, st.subject student_subject, st.level student_level, st.next_sheet student_next, st.workload student_workload,
                         k.created_at stack_created_at
                  FROM submission s JOIN student st ON st.id=s.student_id LEFT JOIN stack k ON k.id=s.stack_id WHERE s.id=?""", (sid,))
    if not s:
        raise SubmissionError("Worksheet not found")
    try:
        s["summary"] = json.loads(s["summary"] or "{}")
    except json.JSONDecodeError:
        s["summary"] = {}
    s.pop("sample_truth", None)
    s.pop("student_workload", None)
    try:
        s["tags"] = json.loads(s.get("tags") or "[]")
    except (json.JSONDecodeError, TypeError):
        s["tags"] = []
    s["approved_by_name"] = (db.one("SELECT name FROM account WHERE id=?", (s["approved_by"],)) or {}).get("name") if s.get("approved_by") else None
    pages = db.q("""SELECT id, page_no, width, height, width_pt, height_pt, sheet_label, level, sheet_number, side, time_start, time_end, minutes,
                           topic, grade_table, status, score, max_score, sheet_idx, face, upside_down, corrected
                    FROM page WHERE submission_id=? ORDER BY page_no""", (sid,))
    qs = db.q("SELECT * FROM question WHERE submission_id=? ORDER BY page_id, position", (sid,))
    by_page: dict[int, list] = {}
    for q in qs:
        _boxes(q)
        by_page.setdefault(q["page_id"], []).append(q)
    overlay_correct = config.get_settings().overlay_correct
    for p in pages:
        p["questions"] = by_page.get(p["id"], [])
        try:
            p["grade_table"] = json.loads(p["grade_table"] or "[]")
        except (json.JSONDecodeError, TypeError):
            p["grade_table"] = []
    s["sheets"] = grades.sheets(pages) if s["status"] in DONE else []
    circles = {sh["front_page_id"]: sh["grade_box"] for sh in s["sheets"] if sh["grade_box"]}
    for p in pages:
        p["grade_circle"] = circles.get(p["id"]) or []
        p["marks"] = corrections.page_marks(p, overlay_correct) if p["status"] == "graded" else []
    s["pages"] = pages
    s["pending_review"] = sum(1 for q in qs if q["needs_review"] and q["reviewed_at"] is None)
    s["changed"] = sum(1 for q in qs if q["mark"] != q["ai_mark"])
    s["missing"] = _missing(s)
    s["queue_position"] = queue_position_job("sub", sid) if s["status"] == "queued" else None
    s["has_corrections"] = (config.dirs()["corrections"] / f"corrections_{sid}.pdf").exists()
    return s


def list_all(student_id: int | None = None, query: str = "", limit: int = 300) -> list[dict]:
    sql = """SELECT s.id, s.student_id, s.level, s.first_sheet, s.sheet_count, s.filename, s.page_count, s.status, s.progress, s.grades,
                    s.kind, s.stack_id, s.tags, s.stack_pos, s.reviewed_at,
                    s.score, s.max_score, s.minutes, s.created_at, s.graded_at, s.approved_at, st.name student_name, st.subject student_subject,
                    (SELECT COUNT(*) FROM question q WHERE q.submission_id=s.id AND q.needs_review=1 AND q.reviewed_at IS NULL) pending_review
             FROM submission s JOIN student st ON st.id=s.student_id WHERE 1=1"""
    args: list = []
    if student_id:
        sql += " AND s.student_id=?"
        args.append(student_id)
    if query:
        sql += " AND (st.name LIKE ? OR s.level LIKE ? OR CAST(s.first_sheet AS TEXT) LIKE ?)"
        args += [f"%{query}%"] * 3
    sql += " ORDER BY s.id DESC LIMIT ?"
    args.append(limit)
    rows = db.q(sql, args)
    for r in rows:
        for k in ("grades", "tags"):
            try:
                r[k] = json.loads(r[k] or "[]")
            except (json.JSONDecodeError, TypeError):
                r[k] = []
    return rows


def review_queue(stack_id: int | None = None) -> list[dict]:
    """Answers the AI wasn't sure about, still to check (for one stack, or all)."""
    rows = db.q(
        """SELECT q.*, p.page_no, p.sheet_label, p.width, p.height, p.upside_down, s.student_id, s.stack_id, st.name student_name
           FROM question q JOIN page p ON p.id=q.page_id JOIN submission s ON s.id=q.submission_id JOIN student st ON st.id=s.student_id
           WHERE q.needs_review=1 AND q.reviewed_at IS NULL AND s.status IN ('needs_review','graded')"""
        + (" AND s.stack_id=?" if stack_id else "") + " ORDER BY s.stack_pos, s.id, p.page_no, q.position", (stack_id,) if stack_id else ())
    for r in rows:
        _boxes(r)
    return rows


# ------------------------------------------------------------------ queue
def queue_position_job(kind: str, jid: int) -> int:
    with _queue.mutex:
        items = [(k, i) for k, i, _ in list(_queue.queue)]
    return items.index((kind, jid)) + 1 if (kind, jid) in items else 1


def _ensure_worker() -> None:
    global _worker
    with _lock:
        if _worker is None or not _worker.is_alive():
            _worker = threading.Thread(target=_work, daemon=True, name="kumark-grader")
            _worker.start()


def _work() -> None:
    global _current
    from . import stacks
    while True:
        kind, jid, only_failed = _queue.get()
        _current = (kind, jid)
        try:
            if kind == "sub" and db.one("SELECT id FROM submission WHERE id=?", (jid,)):
                _grade(jid, only_failed)
            elif kind == "stack" and db.one("SELECT id FROM stack WHERE id=?", (jid,)):
                stacks.process(jid)
            elif kind == "summaries" and db.one("SELECT id FROM stack WHERE id=?", (jid,)):
                stacks.summarize(jid)
        except Exception as e:
            traceback.print_exc()
            try:
                if kind == "sub":
                    db.update("submission", jid, {"status": "failed", "error": str(e) or e.__class__.__name__, "message": "Failed"})
                elif kind == "stack":
                    db.update("stack", jid, {"status": "failed", "error": str(e) or e.__class__.__name__, "message": "Failed"})
            except Exception:
                traceback.print_exc()
        finally:
            _current = None
            db.close()
            _queue.task_done()


def enqueue_job(kind: str, jid: int, only_failed: bool = False) -> None:
    with _queue.mutex:
        waiting = [(k, i) for k, i, _ in list(_queue.queue)]
    if (kind, jid) not in waiting:
        _queue.put((kind, jid, only_failed))
    _ensure_worker()


def enqueue(sid: int, only_failed: bool = False) -> None:
    sub = db.one("SELECT status FROM submission WHERE id=?", (sid,))
    if not sub:
        raise SubmissionError("Worksheet not found")
    if sub["status"] in ACTIVE:
        raise SubmissionError("This worksheet is already being graded")
    db.update("submission", sid, {"status": "queued", "error": "", "progress": 0, "message": "Waiting…"})
    enqueue_job("sub", sid, only_failed)


def busy_job(kind: str, jid: int) -> bool:
    return _current == (kind, jid) or (kind, jid) in [(k, i) for k, i, _ in list(_queue.queue)]


def busy(sid: int) -> bool:
    return busy_job("sub", sid)


# ------------------------------------------------------------------ creating
def create(student_id: int, pdf: bytes, filename: str) -> dict:
    st = db.one("SELECT * FROM student WHERE id=?", (student_id,))
    if not st:
        raise SubmissionError("Choose a student first")
    if not pdf:
        raise SubmissionError("The file is empty.")
    if not pdf[:1024].lstrip().startswith(b"%PDF"):
        raise SubmissionError("That file isn't a PDF.")
    if len(pdf) > 60 * 1024 * 1024:
        raise SubmissionError("That PDF is over 60 MB. Scan at a lower resolution or split it.")
    sid = db.insert("submission", {"student_id": student_id, "filename": (filename or "worksheet.pdf")[:200], "pdf_path": "",
                                   "status": "queued", "message": "Reading the PDF…", "created_at": time.time(),
                                   "model": config.get_settings().gemini_model})
    d = config.dirs()
    pdf_path = d["uploads"] / f"worksheets_{sid}.pdf"
    pdf_path.write_bytes(pdf)
    try:
        pages = pdfio.rasterize(pdf_path, d["pages"] / f"sub_{sid}", config.get_settings().read_dpi)
    except pdfio.PdfError as e:
        _remove_files(sid, str(pdf_path))
        db.run("DELETE FROM page WHERE submission_id=?", (sid,))
        db.run("DELETE FROM submission WHERE id=?", (sid,))
        raise SubmissionError(str(e)) from e
    except Exception as e:
        _remove_files(sid, str(pdf_path))
        db.run("DELETE FROM submission WHERE id=?", (sid,))
        raise SubmissionError(f"Could not read that PDF ({e.__class__.__name__}).") from e
    for i, (path, w, h, wpt, hpt) in enumerate(pages, start=1):
        db.insert("page", {"submission_id": sid, "page_no": i, "image_path": str(path), "width": w, "height": h,
                           "width_pt": wpt, "height_pt": hpt})
    db.update("submission", sid, {"pdf_path": str(pdf_path), "page_count": len(pages), "sample_truth": pdfio.sample_truth(pdf_path),
                                  "status": "failed"})  # enqueue() moves it to queued
    db.log_event(sid, "uploaded", pages=len(pages))
    enqueue(sid)
    return get(sid)


def _context(student: dict, page_no: int, total: int) -> str:
    bits = [f"This is page {page_no} of {total}."]
    if student.get("level"):
        bits.append(f"The student is usually on Kumon Math Level {student['level']}, around sheet {student['next_sheet']}.")
    return " ".join(bits)


def _grade(sid: int, only_failed: bool) -> None:
    t0 = time.time()
    s = config.get_settings()
    sub = db.one("SELECT * FROM submission WHERE id=?", (sid,))
    student = db.one("SELECT * FROM student WHERE id=?", (sub["student_id"],)) or {}
    pages = db.q("SELECT * FROM page WHERE submission_id=? ORDER BY page_no", (sid,))
    todo = [p for p in pages if not only_failed or p["status"] != "graded"]
    db.update("submission", sid, {"status": "grading", "message": f"Reading {len(todo)} pages", "progress": 0})

    def read(p):
        return ai.grade_page(Path(p["image_path"]).read_bytes(), _context(student, p["page_no"], len(pages)), p["page_no"] - 1,
                             sub["sample_truth"] or "", p.get("truth") or "")
    done, failed = 0, None
    for i, res in ai.parallel(read, todo):  # all pages at once
        p = todo[i]
        if not db.one("SELECT id FROM submission WHERE id=?", (sid,)):
            return  # deleted meanwhile
        if isinstance(res, Exception):
            db.update("page", p["id"], {"status": "failed"})
            failed = failed or res
            continue
        done += 1
        db.update("submission", sid, {"message": f"Read {done} of {len(todo)} pages", "progress": done / max(1, len(todo))})
        db.run("DELETE FROM question WHERE page_id=?", (p["id"],))
        for i, q in enumerate(res["questions"]):
            db.insert("question", {
                "page_id": p["id"], "submission_id": sid, "position": i, "number": q["number"],
                "question_text": q["question"], "student_answer": q["student_answer"], "correct_answer": q["correct_answer"],
                "working": q["working"], "mark": q["mark"], "ai_mark": q["mark"], "feedback": q["feedback"],
                "skill": q["skill"], "confidence": q["confidence"], "box": json.dumps(q["box"]),
                "number_box": json.dumps(q.get("number_box") or []),
                "needs_review": int(q["confidence"] < s.review_threshold),
            })
        db.update("page", p["id"], {"sheet_label": res["sheet_label"], "subject": res.get("subject") or "math", "level": res["level"], "sheet_number": res["sheet_number"],
                                     "side": res["side"], "time_start": res["time_start"], "time_end": res["time_end"],
                                     "minutes": res["minutes"], "topic": res["topic"], "status": "graded",
                                     "grade_table": json.dumps(res.get("grade_table") or []),
                                     "raw": json.dumps(res)[:200000]})
        _rescore_page(p["id"])
    if failed:
        raise failed if isinstance(failed, ai.AIError) else ai.AIError(f"Reading stopped: {failed}")
    db.update("submission", sid, {"message": "Writing feedback…", "progress": 0.96})
    _derive_details(sid)
    _rescore(sid)
    _refresh_summary(sid)
    _build_corrections(sid)
    pending = db.one("SELECT COUNT(*) n FROM question WHERE submission_id=? AND needs_review=1 AND reviewed_at IS NULL", (sid,))["n"]
    db.update("submission", sid, {"status": "needs_review" if pending else "graded", "progress": 1, "graded_at": time.time(),
                                  "grading_seconds": round(time.time() - t0, 1), "message": "", "error": ""})
    db.log_event(sid, "graded", seconds=round(time.time() - t0, 1))


def total_minutes(pages: list[dict]) -> float | None:
    """The student's time for the whole upload, from what was written on the pages."""
    per_sheet: dict = {}
    for p in pages:
        if p.get("minutes"):
            key = p.get("sheet_number") or f"page{p['page_no']}"
            per_sheet[key] = max(per_sheet.get(key, 0), p["minutes"])
    if per_sheet:
        return round(sum(per_sheet.values()), 1)
    starts = [p["time_start"] for p in pages if p.get("time_start")]
    ends = [p["time_end"] for p in pages if p.get("time_end")]
    if starts and ends:
        return ai.minutes_between(starts[0], ends[-1])
    return None


def _derive_details(sid: int) -> None:
    sub = db.one("SELECT * FROM submission WHERE id=?", (sid,))
    pages = db.q("SELECT * FROM page WHERE submission_id=? ORDER BY page_no", (sid,))
    levels = Counter(p["level"] for p in pages if p["level"])
    sheets = sorted({p["sheet_number"] for p in pages if p["sheet_number"]})
    changes = {}
    if levels and not sub["level"]:
        changes["level"] = levels.most_common(1)[0][0]
    if sheets and not sub["first_sheet"]:
        changes["first_sheet"] = sheets[0]
        changes["sheet_count"] = sheets[-1] - sheets[0] + 1 if sheets[-1] - sheets[0] < 50 else len(sheets)
    if sub["minutes_source"] != "tutor":
        m = total_minutes(pages)
        changes["minutes"] = m
        changes["minutes_source"] = "worksheet" if m is not None else ""
    db.update("submission", sid, changes)
    if sub["kind"] != "package":  # a stack's packages move the student on when approved
        advance_student(sid)


from . import levels as levels_mod  # noqa: E402
from .levels import LEVELS, SHEETS_PER_LEVEL, level_rank, next_position, subject_name  # noqa: E402  (kept here for older imports)


def advance_student(sid: int) -> None:
    """Move the student's level and next sheet to just past this worksheet,
    unless they are already further on. Never moves a student backwards."""
    sub = db.one("SELECT * FROM submission WHERE id=?", (sid,))
    if not sub or not sub["level"] or not sub["first_sheet"]:
        return
    pages = db.q("SELECT level, sheet_number FROM page WHERE submission_id=?", (sid,))
    sheets = [p["sheet_number"] for p in pages if p["sheet_number"] and (p["level"] or sub["level"]) == sub["level"]]
    last = max(sheets) if sheets else sub["first_sheet"] + (sub["sheet_count"] or 1) - 1
    if sub["first_sheet"] > last:
        last = sub["first_sheet"]
    st = db.one("SELECT subject, level, next_sheet, sheet_known FROM student WHERE id=?", (sub["student_id"],))
    if st is None:
        return
    subj = subject_name(st["subject"])
    level, nxt = next_position(sub["level"], last, subj)
    cur = (level_rank(st["level"], subj), st["next_sheet"] or 0) if st["level"] and st["sheet_known"] else (-2, 0)
    if (level_rank(level, subj), nxt) > cur:
        db.run("UPDATE student SET level=?, next_sheet=?, sheet_known=1 WHERE id=?", (level, nxt, sub["student_id"]))


def _refresh_summary(sid: int) -> None:
    sub = get(sid)
    try:
        summary = ai.summarize(sub["student_name"], sub["pages"])
    except Exception as e:  # marks are still valid without a summary
        summary = {"headline": "", "overall_comment": "", "strengths": [], "focus_areas": [], "next_steps": [], "error": str(e)}
    db.update("submission", sid, {"summary": json.dumps(summary)})


def _build_corrections(sid: int) -> Path | None:
    try:
        return corrections.build(get(sid))
    except Exception:
        traceback.print_exc()
        return None


def _rescore_page(page_id: int) -> None:
    r = db.one("SELECT COALESCE(SUM(mark),0) s, COUNT(*) n FROM question WHERE page_id=?", (page_id,))
    db.update("page", page_id, {"score": r["s"], "max_score": r["n"]})


def _rescore(sid: int) -> None:
    for p in db.q("SELECT id FROM page WHERE submission_id=?", (sid,)):
        _rescore_page(p["id"])
    r = db.one("SELECT COALESCE(SUM(mark),0) s, COUNT(*) n FROM question WHERE submission_id=?", (sid,))
    db.update("submission", sid, {"score": r["s"], "max_score": r["n"]})
    try:  # keep each sheet's grade with the worksheet, for lists
        sub = get(sid)
        summary = [{"label": sh["label"], "grade": sh["grade"], "points": sh["points"], "mistakes": sh["mistakes"]} for sh in grades.sheets(sub["pages"])]
        db.update("submission", sid, {"grades": json.dumps(summary)})
    except Exception:
        traceback.print_exc()


# ------------------------------------------------------------------ editing
def _editable(sid: int) -> dict:
    sub = db.one("SELECT * FROM submission WHERE id=?", (sid,))
    if not sub:
        raise SubmissionError("Worksheet not found")
    if sub["status"] in ACTIVE:
        raise SubmissionError("Wait for grading to finish")
    return sub


def update_question(qid: int, changes: dict) -> dict:
    q = db.one("SELECT * FROM question WHERE id=?", (qid,))
    if not q:
        raise SubmissionError("Question not found")
    sub = _editable(q["submission_id"])
    if sub["status"] == "approved":
        raise SubmissionError("This worksheet is approved. Reopen it to make changes.")
    upd = {"reviewed_at": time.time()}
    if "mark" in changes:
        upd["mark"] = ai.snap_mark(changes["mark"])
    for k in ("feedback", "correct_answer", "student_answer"):
        if k in changes and changes[k] is not None:
            upd[k] = str(changes[k])[:2000]
    db.update("question", qid, upd)
    _rescore(q["submission_id"])
    pending = db.one("SELECT COUNT(*) n FROM question WHERE submission_id=? AND needs_review=1 AND reviewed_at IS NULL", (q["submission_id"],))["n"]
    db.update("submission", q["submission_id"], {"status": "needs_review" if pending else "graded"})
    db.log_event(q["submission_id"], "question_edit", question=qid, ai=q["ai_mark"], mark=upd.get("mark", q["mark"]))
    return get(q["submission_id"])


def update_details(sid: int, data: dict) -> dict:
    _editable(sid)
    changes = {}
    if "level" in data:
        lv = ai.clean_level(data["level"]) if str(data["level"]).strip() else ""
        if str(data["level"]).strip() and not lv:
            raise SubmissionError(f"'{data['level']}' isn't a Kumon level")
        changes["level"] = lv
    if "first_sheet" in data:
        v = str(data["first_sheet"]).strip()
        if v and (not v.isdigit() or not 0 < int(v) < 10000):
            raise SubmissionError("Sheet number must be a whole number")
        changes["first_sheet"] = int(v) if v else None
        if v and not data.get("sheet_count"):
            changes.setdefault("sheet_count", 1)
    if "sheet_count" in data and str(data["sheet_count"]).strip():
        c = int(float(data["sheet_count"]))
        changes["sheet_count"] = max(1, min(50, c))
    if "minutes" in data:
        v = str(data["minutes"]).strip()
        if v:
            try:
                m = float(v)
            except ValueError:
                raise SubmissionError("Minutes must be a number")
            if not 0 < m <= 600:
                raise SubmissionError("Minutes must be between 1 and 600")
            changes.update(minutes=round(m, 1), minutes_source="tutor")
        else:
            changes.update(minutes=None, minutes_source="")
    db.update("submission", sid, changes)
    advance_student(sid)
    return get(sid)


def approve(sid: int, tutor_seconds: float | None = None, account_id: int | None = None) -> dict:
    sub = get(sid)
    if sub["status"] not in ("needs_review", "graded"):
        raise SubmissionError("Only graded worksheets can be approved")
    now = time.time()
    db.run("UPDATE question SET reviewed_at=? WHERE submission_id=? AND reviewed_at IS NULL", (now, sid))
    if sub["changed"] or not (sub["summary"] or {}).get("headline"):
        _refresh_summary(sid)
    changes = {"status": "approved", "approved_at": now, "approved_by": account_id}
    if tutor_seconds is not None:
        try:
            changes["tutor_seconds"] = round(max(0.0, min(float(tutor_seconds), 4 * 3600)), 1)
        except (TypeError, ValueError):
            pass
    db.update("submission", sid, changes)
    _build_corrections(sid)
    advance_student(sid)
    _advance_workload(sid)
    db.log_event(sid, "approved")
    _stack_status(sid)
    return get(sid)


def _advance_workload(sid: int) -> None:
    """For a workload that counts on (not tied to the booklet), remember which set comes next."""
    from . import workloads
    sub = db.one("SELECT student_id, workload_index FROM submission WHERE id=?", (sid,))
    if not sub or sub["workload_index"] is None:
        return
    st = db.one("SELECT workload, workload_pos FROM student WHERE id=?", (sub["student_id"],))
    try:
        w = workloads.parse(json.loads(st["workload"] or "[]"))
    except (ValueError, TypeError, json.JSONDecodeError):
        return
    if w and not workloads.anchored(w) and sub["workload_index"] + 1 > (st["workload_pos"] or 0):
        db.run("UPDATE student SET workload_pos=? WHERE id=?", (sub["workload_index"] + 1, sub["student_id"]))


def _stack_status(sid: int) -> None:
    from . import stacks
    sub = db.one("SELECT stack_id FROM submission WHERE id=?", (sid,))
    if sub and sub["stack_id"]:
        stacks.update_status(sub["stack_id"])


def mark_reviewed(sid: int) -> dict:
    """The instructor has been through this workbook: its unsure answers stand as they are now."""
    sub = _editable(sid)
    if sub["status"] not in ("needs_review", "graded") or sub.get("reviewed_at"):
        raise SubmissionError("This workbook isn't waiting for review")
    now = time.time()
    db.run("UPDATE question SET reviewed_at=? WHERE submission_id=? AND needs_review=1 AND reviewed_at IS NULL", (now, sid))
    db.update("submission", sid, {"status": "graded", "reviewed_at": now})
    _stack_status(sid)
    return get(sid)


def review_order(stack_id: int | None = None) -> list[dict]:
    """Workbooks waiting for review, in the order they're fed: oldest stack first, then each
    student in stack order with their workbooks one after another. Stacks still being read or
    sorted out wait until they're ready."""
    rows = db.q("""SELECT s.id, s.stack_id, s.student_id, s.stack_pos, s.level, s.first_sheet, s.sheet_count, s.created_at,
                          st.name student_name, st.subject student_subject, k.created_at stack_created
                   FROM submission s JOIN student st ON st.id=s.student_id LEFT JOIN stack k ON k.id=s.stack_id
                   WHERE s.status IN ('needs_review','graded') AND s.reviewed_at IS NULL
                     AND (s.stack_id IS NULL OR k.status IN ('review','ready','printed'))"""
                + (" AND s.stack_id=?" if stack_id else ""), (stack_id,) if stack_id else ())
    first = {}
    for r in rows:
        key = (r["stack_id"], r["student_id"])
        first[key] = min(first.get(key, 10 ** 9), r["stack_pos"] or 0)
    rows.sort(key=lambda r: (r["stack_id"] is None, r["stack_created"] or r["created_at"], r["stack_id"] or 0,
                             first[(r["stack_id"], r["student_id"])], r["stack_pos"] or 0, r["id"]))
    return [{"id": r["id"], "stack_id": r["stack_id"], "student_id": r["student_id"], "student_name": r["student_name"],
             "student_subject": levels_mod.subject_name(r["student_subject"]),
             "label": label_of(r)} for r in rows]


def label_of(r: dict) -> str:
    if not r.get("level") or not r.get("first_sheet"):
        return ""
    last = r["first_sheet"] + max(1, r.get("sheet_count") or 1) - 1
    return f"{r['level']} {r['first_sheet']}" + (f"–{last}" if last != r["first_sheet"] else "")


def reopen(sid: int) -> dict:
    sub = _editable(sid)
    if sub["status"] != "approved":
        return get(sid)
    pending = db.one("SELECT COUNT(*) n FROM question WHERE submission_id=? AND needs_review=1 AND reviewed_at IS NULL", (sid,))["n"]
    db.update("submission", sid, {"status": "needs_review" if pending else "graded", "approved_at": None, "reviewed_at": None})
    _stack_status(sid)
    return get(sid)


def rebuild_corrections(sid: int) -> Path:
    sub = _editable(sid)
    if sub["status"] == "failed":
        raise SubmissionError("This worksheet hasn't been graded")
    return corrections.build(get(sid))


def _remove_files(sid: int, pdf_path: str = "") -> None:
    d = config.dirs()
    shutil.rmtree(d["pages"] / f"sub_{sid}", ignore_errors=True)
    for p in (Path(pdf_path) if pdf_path else None, d["corrections"] / f"corrections_{sid}.pdf"):
        if p:
            try:
                p.unlink(missing_ok=True)
            except OSError:
                pass


def delete(sid: int) -> None:
    sub = db.one("SELECT * FROM submission WHERE id=?", (sid,))
    if not sub:
        return
    if sub["kind"] == "package" and sub["stack_id"]:
        raise SubmissionError("This worksheet belongs to a stack. Delete the stack, or give its pile to someone else on the stack page.")
    if busy(sid):
        raise SubmissionError("Wait for grading to finish before deleting")
    db.run("DELETE FROM page WHERE submission_id=?", (sid,))  # its questions go with the pages
    db.run("DELETE FROM submission WHERE id=?", (sid,))
    _remove_files(sid, sub["pdf_path"])


def resume_interrupted() -> None:
    """Worksheets and stacks that were being read when Kumark closed go back in the queue."""
    from . import stacks
    stacks.resume_interrupted()
    for s in db.q("SELECT id FROM submission WHERE status IN ('queued','grading','uploaded') ORDER BY id"):
        db.update("submission", s["id"], {"status": "failed"})
        try:
            enqueue(s["id"], only_failed=True)
        except SubmissionError:
            pass
