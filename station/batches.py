"""The grading batch: one student's stack, from scan to printed marks.

States: setup -> scanning -> scanned_a -> (scanning ->) scanned_b -> grading
        -> review (if any answer needs a tutor) -> ready_to_print -> printing -> done
A batch can be cancelled at any point. Long steps run on a background thread;
the web app polls GET /api/batches/{id} for progress.
"""
from __future__ import annotations

import json
import shutil
import threading
import time
import traceback
from pathlib import Path

import numpy as np

from . import config, db, devices, grading, overlay, pipeline, templates

_jobs: dict[int, threading.Thread] = {}


class BatchError(RuntimeError):
    pass


# ------------------------------------------------------------------ queries
def get(batch_id: int) -> dict:
    b = db.one("SELECT * FROM batch WHERE id=?", (batch_id,))
    if not b:
        raise BatchError(f"Batch {batch_id} not found")
    b["student"] = db.one("SELECT * FROM student WHERE id=?", (b["student_id"],))
    b["pages"] = db.q("SELECT id, sheet_id, side, scan_index, match_score, align_score, status, score FROM page WHERE batch_id=? ORDER BY side, scan_index", (batch_id,))
    counts = db.one(
        """SELECT COUNT(*) total,
                  SUM(CASE WHEN a.needs_review=1 AND a.reviewed_at IS NULL THEN 1 ELSE 0 END) pending,
                  SUM(CASE WHEN a.needs_review=0 THEN 1 ELSE 0 END) auto
           FROM answer a JOIN page p ON p.id=a.page_id WHERE p.batch_id=?""",
        (batch_id,),
    )
    b["answers"] = {k: v or 0 for k, v in counts.items()}
    b["running"] = batch_id in _jobs and _jobs[batch_id].is_alive()
    b["expected_a"] = expected_ids(b, "a")
    b["expected_b"] = expected_ids(b, "b") if b["sides"] == 2 else []
    return b


def recent(limit: int = 20) -> list[dict]:
    return db.q(
        """SELECT b.*, s.display_name FROM batch b JOIN student s ON s.id=b.student_id
           ORDER BY b.id DESC LIMIT ?""",
        (limit,),
    )


def expected_ids(b: dict, side: str) -> list[str]:
    return [templates.sheet_id(b["level"], n, side) for n in range(b["first_sheet"], b["first_sheet"] + b["count"])]


def missing_templates(level: str, first: int, count: int, sides: int) -> list[str]:
    need = []
    for side in ("a", "b")[:sides]:
        for n in range(first, first + count):
            sid = templates.sheet_id(level, n, side)
            if not templates.key_complete(sid):
                need.append(sid)
    return need


# ------------------------------------------------------------------ actions
def create(student_id: int, first_sheet: int, count: int, sides: int, level: str | None = None) -> dict:
    st = db.one("SELECT * FROM student WHERE id=?", (student_id,))
    if not st:
        raise BatchError("Student not found")
    level = (level or st["level"]).upper()
    if sides not in (1, 2) or not 1 <= count <= 50:
        raise BatchError("Sheets must be 1 to 50 and sides 1 or 2")
    missing = missing_templates(level, first_sheet, count, sides)
    if missing:
        shown = ", ".join(templates.display(m) for m in missing[:6])
        raise BatchError(f"Templates or answer keys missing for: {shown}{' and more' if len(missing) > 6 else ''}. Add them on the Worksheets screen.")
    bid = db.insert("batch", {"student_id": student_id, "level": level, "first_sheet": first_sheet, "count": count, "sides": sides, "status": "setup", "started_at": time.time()})
    db.log_event(bid, "batch_created")
    return get(bid)


def _set(bid: int, **changes) -> None:
    db.update("batch", bid, changes)


def _spawn(bid: int, fn, *args) -> None:
    if bid in _jobs and _jobs[bid].is_alive():
        raise BatchError("This batch is already busy")

    def runner():
        try:
            fn(bid, *args)
        except Exception as e:  # shown to the tutor on screen
            traceback.print_exc()
            _set(bid, error=str(e), message=str(e))
        finally:
            db.close()

    t = threading.Thread(target=runner, daemon=True)
    _jobs[bid] = t
    t.start()


def start_scan(bid: int, side: str) -> None:
    b = get(bid)
    if b["status"] in ("cancelled", "done"):
        raise BatchError("Batch is finished")
    if side == "b" and b["sides"] == 1:
        raise BatchError("This batch is single-sided")
    _set(bid, status="scanning", error="", message=f"Scanning side {side}…", progress=0)
    _spawn(bid, _scan_job, side, None)


def import_images(bid: int, side: str, files: list[tuple[str, bytes]]) -> None:
    """Fallback: pages scanned with another app and uploaded."""
    folder = _side_dir(bid, side)
    for i, (name, data) in enumerate(files, start=1):
        ext = Path(name).suffix.lower() or ".png"
        (folder / f"page_{i:04d}{ext}").write_bytes(data)
    _set(bid, status="scanning", error="", message=f"Processing uploaded side {side}…", progress=0)
    _spawn(bid, _scan_job, side, folder)


def _side_dir(bid: int, side: str) -> Path:
    d = config.DIRS["scans"] / f"batch_{bid}" / side
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True, exist_ok=True)
    return d


def _scan_job(bid: int, side: str, uploaded: Path | None) -> None:
    b = get(bid)
    expected = expected_ids(b, side)
    if uploaded is None:
        folder = _side_dir(bid, side)
        paths = devices.scan_feeder(folder, expected)
    else:
        paths = devices._images_in(uploaded)
    db.run("DELETE FROM answer WHERE page_id IN (SELECT id FROM page WHERE batch_id=? AND side=?)", (bid, side))
    db.run("DELETE FROM page WHERE batch_id=? AND side=?", (bid, side))
    found, problems = [], []
    for i, p in enumerate(paths):
        _set(bid, message=f"Matching page {i + 1} of {len(paths)}…", progress=(i + 1) / max(1, len(paths)))
        row = {"batch_id": bid, "side": side, "scan_path": str(p), "scan_index": i}
        try:
            al = pipeline.identify_and_align(pipeline.load_gray(str(p)), expected)
            row.update(sheet_id=al.sheet_id, match_score=al.match_score, align_score=al.align_score,
                       homography=json.dumps(al.homography.tolist()), status="aligned")
            if al.match_score < 0.5:
                row["status"] = "low_match"
                problems.append(f"page {i + 1} matched {templates.display(al.sheet_id)} only weakly")
            found.append(al.sheet_id)
        except pipeline.PipelineError as e:
            row.update(status="failed")
            problems.append(f"page {i + 1}: {e}")
        db.insert("page", row)
    dupes = sorted({s for s in found if found.count(s) > 1})
    missing = [s for s in expected if s not in found]
    if dupes:
        problems.append("same sheet scanned twice: " + ", ".join(templates.display(s) for s in dupes))
    if missing:
        problems.append("not found: " + ", ".join(templates.display(s) for s in missing))
    status = f"scanned_{side}"
    msg = f"{len(found)} of {len(expected)} pages matched."
    _set(bid, status=status, progress=1, message=msg + (" Check: " + "; ".join(problems) if problems else ""),
         error="; ".join(problems) if (missing or dupes) else "")
    db.log_event(bid, f"scan_{side}_done", pages=len(paths), matched=len(found))


def start_grade(bid: int) -> None:
    b = get(bid)
    ready = "scanned_b" if b["sides"] == 2 else "scanned_a"
    if b["status"] not in (ready, "review", "ready_to_print"):
        raise BatchError("Scan all sides before grading")
    _set(bid, status="grading", error="", message="Grading…", progress=0)
    _spawn(bid, _grade_job)


def _grade_job(bid: int) -> None:
    s = config.get_settings()
    pages = db.q("SELECT * FROM page WHERE batch_id=? AND sheet_id IS NOT NULL AND status!='failed' ORDER BY side, scan_index", (bid,))
    crop_dir = config.DIRS["crops"] / f"batch_{bid}"
    crop_dir.mkdir(parents=True, exist_ok=True)
    db.run("DELETE FROM answer WHERE page_id IN (SELECT id FROM page WHERE batch_id=?)", (bid,))
    for i, page in enumerate(pages):
        _set(bid, message=f"Reading {templates.display(page['sheet_id'])} ({i + 1} of {len(pages)})…", progress=i / max(1, len(pages)))
        scan = pipeline.load_gray(page["scan_path"])
        h = np.array(json.loads(page["homography"]), dtype=np.float64)
        aligned = pipeline.Aligned(page["sheet_id"], h, pipeline.warp(scan, h, page["sheet_id"]), page["align_score"] or 0, page["match_score"] or 0)
        cs = pipeline.crops(aligned)
        items = []
        for c in cs:
            png = grading.crop_png(c["image"])
            path = crop_dir / f"p{page['id']}_q{c['q']}.png"
            path.write_bytes(png)
            items.append({"q": c["q"], "png": png, "path": str(path), "ink": c["ink_ratio"]})
        readings = grading.read_page(items, page["scan_path"])
        key = templates.load_key(page["sheet_id"])
        for it, r in zip(items, readings):
            key_text = key["answers"].get(str(it["q"]), "")
            verdict = "correct" if grading.compare(r.text, key_text, key["rules"]) else "wrong"
            review, reason = grading.route(r, it["ink"], s.review_threshold)
            db.insert("answer", {
                "page_id": page["id"], "question_no": it["q"], "crop_path": it["path"], "ink_ratio": it["ink"],
                "read_text": r.text, "confidence": r.confidence, "key_text": key_text, "verdict": verdict,
                "ai_verdict": verdict, "needs_review": int(review), "review_reason": reason, "source": r.source,
            })
        _score_page(page["id"])
    _refresh_status(bid)
    db.log_event(bid, "grade_done")


def _score_page(page_id: int) -> None:
    ans = db.q("SELECT verdict, needs_review, reviewed_at FROM answer WHERE page_id=?", (page_id,))
    if not ans:
        return
    pending = any(a["needs_review"] and a["reviewed_at"] is None for a in ans)
    score = None if pending else round(100 * sum(a["verdict"] == "correct" for a in ans) / len(ans))
    db.update("page", page_id, {"score": score, "status": "graded" if not pending else "review"})


def _refresh_status(bid: int) -> None:
    b = get(bid)
    if b["status"] in ("cancelled", "done", "printing"):
        return
    pending = b["answers"]["pending"]
    if pending:
        _set(bid, status="review", progress=1, message=f"{pending} answer{'s' if pending != 1 else ''} need a tutor.")
    else:
        _set(bid, status="ready_to_print", progress=1, message="All answers graded. Ready to print.")


def decide(answer_id: int, verdict: str, corrected_text: str | None = None) -> dict:
    if verdict not in ("correct", "wrong"):
        raise BatchError("Verdict must be correct or wrong")
    a = db.one("SELECT a.*, p.batch_id FROM answer a JOIN page p ON p.id=a.page_id WHERE a.id=?", (answer_id,))
    if not a:
        raise BatchError("Answer not found")
    changes = {"verdict": verdict, "reviewed_at": time.time(), "source": "tutor", "needs_review": 1}
    if corrected_text is not None:
        changes["read_text"] = corrected_text
    db.update("answer", answer_id, changes)
    _score_page(a["page_id"])
    _refresh_status(a["batch_id"])
    db.log_event(a["batch_id"], "review_decision", answer=answer_id, verdict=verdict, ai=a["ai_verdict"])
    return {"ok": True, "batch_id": a["batch_id"]}


def review_queue() -> list[dict]:
    return db.q(
        """SELECT a.id, a.question_no, a.read_text, a.confidence, a.key_text, a.verdict, a.review_reason,
                  p.id page_id, p.sheet_id, p.batch_id, s.display_name
           FROM answer a JOIN page p ON p.id=a.page_id JOIN batch b ON b.id=p.batch_id JOIN student s ON s.id=b.student_id
           WHERE a.needs_review=1 AND a.reviewed_at IS NULL AND b.status NOT IN ('cancelled')
           ORDER BY b.id, p.side, p.scan_index, a.question_no"""
    )


def start_print(bid: int) -> None:
    b = get(bid)
    if b["status"] != "ready_to_print" and b["status"] != "done":
        raise BatchError("Resolve every flagged answer before printing")
    _set(bid, status="printing", error="", message="Building marks…", progress=0)
    _spawn(bid, _print_job)


def _print_job(bid: int) -> None:
    s = config.get_settings()
    b = get(bid)
    pages = db.q("SELECT * FROM page WHERE batch_id=? AND sheet_id IS NOT NULL AND status!='failed'", (bid,))
    answers = {p["id"]: db.q("SELECT * FROM answer WHERE page_id=?", (p["id"],)) for p in pages}
    duplex = s.duplex_print and b["sides"] == 2
    ordered = overlay.order_for_print(pages, duplex)
    st = b["student"]["display_name"]
    out = config.DIRS["prints"] / f"batch_{bid}_marks.pdf"
    overlay.build_pdf(b, ordered, answers, out, st)
    _set(bid, message="Sending to printer…", progress=0.5)
    result = devices.print_pdf(out, duplex)
    db.insert("print_job", {"batch_id": bid, "pdf_path": str(out), "duplex": int(duplex), "status": result, "sent_at": time.time()})
    db.run("UPDATE student SET next_sheet=? WHERE id=? AND next_sheet<?", (b["first_sheet"] + b["count"], b["student_id"], b["first_sheet"] + b["count"]))
    _set(bid, status="done", progress=1, finished_at=time.time(), message=f"Printed: {result}")
    db.log_event(bid, "print_done")


def cancel(bid: int) -> None:
    _set(bid, status="cancelled", message="Cancelled", finished_at=time.time())


def page_detail(page_id: int) -> dict:
    p = db.one("SELECT * FROM page WHERE id=?", (page_id,))
    if not p:
        raise BatchError("Page not found")
    p["answers"] = db.q("SELECT * FROM answer WHERE page_id=? ORDER BY question_no", (page_id,))
    return p


# ------------------------------------------------------------------ KPIs
def kpis() -> dict:
    s = config.get_settings()
    done = db.q("SELECT * FROM batch WHERE status='done'")
    sheets = sum(b["count"] * b["sides"] for b in done)
    minutes = sum(((b["finished_at"] or b["started_at"]) - b["started_at"]) / 60 for b in done)
    per_sheet = minutes / sheets if sheets else None
    a = db.one(
        """SELECT COUNT(*) total,
                  SUM(CASE WHEN needs_review=0 THEN 1 ELSE 0 END) auto,
                  SUM(CASE WHEN reviewed_at IS NOT NULL THEN 1 ELSE 0 END) reviewed,
                  SUM(CASE WHEN reviewed_at IS NOT NULL AND verdict!=ai_verdict THEN 1 ELSE 0 END) overridden
           FROM answer"""
    )
    a = {k: v or 0 for k, v in a.items()}
    saved = None
    if per_sheet is not None and s.manual_minutes_per_sheet > 0:
        saved = max(0.0, 1 - per_sheet / s.manual_minutes_per_sheet)
    week_ago = time.time() - 7 * 86400
    return {
        "batches_done": len(done),
        "batches_this_week": sum(1 for b in done if (b["finished_at"] or 0) > week_ago),
        "sheets_marked": sheets,
        "minutes_per_sheet": round(per_sheet, 2) if per_sheet is not None else None,
        "manual_minutes_per_sheet": s.manual_minutes_per_sheet or None,
        "time_saved": round(saved, 3) if saved is not None else None,
        "answers": a["total"],
        "auto_rate": round(a["auto"] / a["total"], 3) if a["total"] else None,
        "reviewed": a["reviewed"],
        "override_rate": round(a["overridden"] / a["reviewed"], 3) if a["reviewed"] else None,
        "pending_review": len(review_queue()),
    }
