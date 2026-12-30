"""Stacks: one scan of many students' worksheets, sorted into packages.

uploading -> reading -> sorting -> sort (something to settle) | review -> ready -> printed
                                -> blocked (the two passes don't match)      failed -> retry

A stack is scanned in parts of up to 50 sheets. With one side per pass, each
part is scanned twice: the up faces, then the turned-over stack for the down
faces. Every page is read once (the same AI call marks it), then the stack is
sorted into runs, matched to students and cut into packages by workload.
Packages are ordinary worksheets that carry a link back to their stack, so
reviewing and approving work exactly as for a one-student upload.
"""
from __future__ import annotations

import json
import shutil
import time
import traceback
from pathlib import Path

from . import ai, config, corrections, db, grades, pdfio, sorting, workloads
from . import levels
from .levels import label, linear, level_rank, next_position

MAX_PAGES_PER_FILE = 110  # 50 sheets both sides, with room to spare
SORTED = ("sort", "review", "ready", "printed", "empty")


class StackError(RuntimeError):
    pass


def _j(v, default):
    try:
        out = json.loads(v) if v else default
        return out if isinstance(out, type(default)) else default
    except (TypeError, ValueError):
        return default


# ------------------------------------------------------------------ creating


def create(account_id: int | None) -> dict:
    s = config.get_settings()
    sid = db.insert("stack", {"created_at": time.time(), "created_by": account_id, "scanner_mode": s.scanner_mode,
                              "status": "uploading", "files": "[]", "decisions": "{}"})
    return get(sid)


def _row(stack_id: int) -> dict:
    st = db.one("SELECT * FROM stack WHERE id=?", (stack_id,))
    if not st:
        raise StackError("Stack not found")
    return st


def add_file(stack_id: int, part: int, pass_no: int, pdf: bytes, filename: str, max_pages: int = MAX_PAGES_PER_FILE) -> dict:
    """Add one scanned PDF. pass_no 1 = up faces, 2 = down faces, 0 = both in
    one file (interleaved for a two-sided scanner; up faces then down faces
    for a one-sided scanner's two passes saved together)."""
    st = _row(stack_id)
    if st["status"] not in ("uploading", "blocked"):
        raise StackError("This stack has already been read. Start a new stack for more pages.")
    if not 1 <= part <= 20:
        raise StackError("A stack can have at most 20 parts")
    if pass_no not in (0, 1, 2):
        raise StackError("Unknown scan pass")
    if st["scanner_mode"] == "both_sides" and pass_no != 0:
        raise StackError("This stack is scanned both sides in one pass: add one file per part.")
    if not pdf:
        raise StackError("The file is empty.")
    if not pdf[:1024].lstrip().startswith(b"%PDF"):
        raise StackError("That file isn't a PDF.")
    if len(pdf) > 80 * 1024 * 1024:
        raise StackError("That PDF is over 80 MB. Scan at a lower resolution or in smaller parts.")
    d = config.dirs()
    path = d["uploads"] / f"stack_{stack_id}_part{part}_pass{pass_no}.pdf"
    path.write_bytes(pdf)
    out_dir = d["pages"] / f"stack_{stack_id}"
    try:
        pages = pdfio.rasterize(path, out_dir, config.get_settings().page_dpi, max_pages, prefix=f"p{part}s{pass_no}")
    except pdfio.PdfError as e:
        path.unlink(missing_ok=True)
        raise StackError(str(e)) from e
    except Exception as e:
        path.unlink(missing_ok=True)
        raise StackError(f"Could not read that PDF ({e.__class__.__name__}).") from e
    n = len(pages)
    if pass_no == 0 and n % 2:
        path.unlink(missing_ok=True)
        raise StackError(f"This file has {n} pages, an odd number, so a page is missing. "
                         + ("A two-sided scan has two pages for every sheet." if st["scanner_mode"] == "both_sides"
                            else "Both passes in one file need the same number of pages.")
                         + " Turn off the scanner's skip-blank-pages option and scan again.")
    truth = _j(pdfio.sample_truth(path), {}).get("pages", [])
    # replace what this part had for these passes
    passes = (1, 2) if pass_no == 0 else (pass_no,)
    for old in db.q(f"SELECT id, image_path FROM page WHERE stack_id=? AND part=? AND pass_no IN ({','.join('?' * len(passes))})",
                    (stack_id, part, *passes)):
        db.run("DELETE FROM page WHERE id=?", (old["id"],))
    files = [f for f in _j(st["files"], []) if not (f["part"] == part and (f["pass"] in passes or f["pass"] == 0 or pass_no == 0))]
    for i, (img, w, h, wpt, hpt) in enumerate(pages):
        if pass_no == 0 and st["scanner_mode"] == "both_sides":
            p_no, pos = (1 if i % 2 == 0 else 2), i // 2
        elif pass_no == 0:
            p_no, pos = (1, i) if i < n // 2 else (2, i - n // 2)
        else:
            p_no, pos = pass_no, i
        db.insert("page", {"submission_id": None, "stack_id": stack_id, "part": part, "pass_no": p_no, "pass_pos": pos,
                           "page_no": pos + 1, "image_path": str(img), "width": w, "height": h, "width_pt": wpt, "height_pt": hpt,
                           "fingerprint": pdfio.fingerprint(img), "truth": json.dumps(truth[i]) if i < len(truth) else "",
                           "status": "pending"})
    files.append({"part": part, "pass": pass_no, "path": str(path), "filename": (filename or "scan.pdf")[:120], "pages": n})
    files.sort(key=lambda f: (f["part"], f["pass"]))
    db.update("stack", stack_id, {"files": json.dumps(files), "page_count": db.one("SELECT COUNT(*) n FROM page WHERE stack_id=?", (stack_id,))["n"]})
    return get(stack_id)


def remove_part(stack_id: int, part: int) -> dict:
    st = _row(stack_id)
    if st["status"] not in ("uploading", "blocked"):
        raise StackError("This stack has already been read.")
    for p in db.q("SELECT id, image_path FROM page WHERE stack_id=? AND part=?", (stack_id, part)):
        Path(p["image_path"]).unlink(missing_ok=True)
        db.run("DELETE FROM page WHERE id=?", (p["id"],))
    files = []
    for f in _j(st["files"], []):
        if f["part"] == part:
            Path(f["path"]).unlink(missing_ok=True)
        else:
            files.append(f)
    db.update("stack", stack_id, {"files": json.dumps(files), "page_count": db.one("SELECT COUNT(*) n FROM page WHERE stack_id=?", (stack_id,))["n"]})
    return get(stack_id)


def _parts(st: dict) -> dict[int, dict]:
    parts: dict[int, dict] = {}
    for f in _j(st["files"], []):
        parts.setdefault(f["part"], {})[f["pass"]] = f
    return parts


def start(stack_id: int) -> dict:
    from . import submissions
    st = _row(stack_id)
    if st["status"] not in ("uploading", "blocked", "failed"):
        raise StackError("This stack is already being read")
    parts = _parts(st)
    if not parts:
        raise StackError("Add the scanned PDF first")
    for part, passes in sorted(parts.items()):
        if st["scanner_mode"] == "one_side" and 0 not in passes and not (1 in passes and 2 in passes):
            missing = "down faces (the second pass)" if 1 in passes else "up faces (the first pass)"
            raise StackError(f"Part {part} still needs its {missing}.")
    db.run("UPDATE stack SET status='reading', error='', problem='', message='Waiting…', progress=0, started_at=COALESCE(started_at, ?) WHERE id=?",
           (time.time(), stack_id))
    submissions.enqueue_job("stack", stack_id)
    return get(stack_id)


# ------------------------------------------------------------------ reading


def _save_page(p: dict, res: dict, s) -> None:
    db.run("DELETE FROM question WHERE page_id=?", (p["id"],))
    for i, q in enumerate(res["questions"]):
        db.insert("question", {
            "page_id": p["id"], "submission_id": None, "position": i, "number": q["number"],
            "question_text": q["question"], "student_answer": q["student_answer"], "correct_answer": q["correct_answer"],
            "working": q["working"], "mark": q["mark"], "ai_mark": q["mark"], "feedback": q["feedback"],
            "skill": q["skill"], "confidence": q["confidence"], "box": json.dumps(q["box"]),
            "number_box": json.dumps(q.get("number_box") or []), "needs_review": int(q["confidence"] < s.review_threshold),
        })
    blank = res["blank"] or (not res["questions"] and not res["level"] and not res["sheet_number"])
    db.update("page", p["id"], {"sheet_label": res["sheet_label"], "subject": res.get("subject") or "math", "level": res["level"], "sheet_number": res["sheet_number"],
                                 "side": res["side"], "time_start": res["time_start"], "time_end": res["time_end"],
                                 "minutes": res["minutes"], "topic": res["topic"], "status": "graded",
                                 "grade_table": json.dumps(res.get("grade_table") or []), "written_name": res["written_name"],
                                 "own_name": res["own_name"], "blank": int(blank), "upside_down": int(res["upside_down"]),
                                 "sheet_confidence": res["sheet_confidence"], "raw": json.dumps(res)[:200000]})
    r = db.one("SELECT COALESCE(SUM(mark),0) s, COUNT(*) n FROM question WHERE page_id=?", (p["id"],))
    db.update("page", p["id"], {"score": r["s"], "max_score": r["n"]})


def process(stack_id: int) -> None:
    """Read every page that hasn't been read, then sort the stack."""
    st = _row(stack_id)
    pages = db.q("SELECT * FROM page WHERE stack_id=? ORDER BY part, pass_no, pass_pos", (stack_id,))
    todo = [p for p in pages if p["status"] != "graded"]
    s = config.get_settings()
    db.update("stack", stack_id, {"status": "reading", "message": f"Reading {len(todo)} pages", "progress": 0})
    ctx = "Each page comes from a stack of several students' worksheets scanned together."

    # Pages go to Gemini a few at a time, in scan order: on a two-sided scan that is each sheet's front and back.
    todo.sort(key=lambda p: (p["part"], p["pass_pos"], p["pass_no"]))
    per = max(1, min(int(s.ai_pages_per_request or 1), 4))
    groups = [todo[i:i + per] for i in range(0, len(todo), per)]

    def read(group):
        return ai.grade_pages([{"png": Path(p["image_path"]).read_bytes(), "page_truth": p["truth"] or ""} for p in group], ctx)
    done, failed = 0, None
    for gi, res in ai.parallel(read, groups):  # all requests at once; results are saved as they come back
        if not db.one("SELECT id FROM stack WHERE id=?", (stack_id,)):
            return  # deleted meanwhile
        if isinstance(res, Exception):
            for p in groups[gi]:
                db.update("page", p["id"], {"status": "failed"})
            failed = failed or res
            continue
        for p, r in zip(groups[gi], res):
            _save_page(p, r, s)
            done += 1
        db.update("stack", stack_id, {"message": f"Read {done} of {len(todo)} pages", "progress": done / max(1, len(todo)) * 0.94})
    if failed:
        raise failed if isinstance(failed, ai.AIError) else ai.AIError(f"Reading stopped: {failed}")
    db.update("stack", stack_id, {"status": "sorting", "message": "Sorting…", "progress": 0.96})
    sort(stack_id)
    summarize(stack_id)


def resume_interrupted() -> None:
    from . import submissions
    for st in db.q("SELECT id FROM stack WHERE status IN ('reading','sorting') ORDER BY id"):
        submissions.enqueue_job("stack", st["id"])


# ------------------------------------------------------------------ sorting


def _rotate_page(p: dict) -> None:
    """Turn a page image and everything read from it by 180 degrees."""
    from PIL import Image
    with Image.open(p["image_path"]) as im:
        im.rotate(180).save(p["image_path"])

    def flip(b):
        return [1000 - b[2], 1000 - b[3], 1000 - b[0], 1000 - b[1]] if isinstance(b, list) and len(b) == 4 else b
    for q in db.q("SELECT id, box, number_box FROM question WHERE page_id=?", (p["id"],)):
        db.update("question", q["id"], {"box": json.dumps(flip(_j(q["box"], []))), "number_box": json.dumps(flip(_j(q["number_box"], [])))})
    gt = _j(p["grade_table"], [])
    for g in gt:  # stored as "box" (grades.clean_table)
        for key in ("box", "box_2d"):
            if key in g:
                g[key] = flip(g[key] or [])
    db.update("page", p["id"], {"rot": (p["rot"] + 180) % 360, "upside_down": 0 if p["upside_down"] else 1,
                                 "grade_table": json.dumps(gt), "fingerprint": pdfio.fingerprint(Path(p["image_path"]))})


def _faces(stack_id: int, st: dict) -> tuple[list[tuple[dict, dict]], dict | None]:
    """(up, down) page pairs in stack order, or a problem when two passes differ."""
    s = config.get_settings()
    faces: list[tuple[dict, dict]] = []
    decisions = _j(st["decisions"], {})
    for part in sorted(_parts(st)):
        pages = db.q("SELECT * FROM page WHERE stack_id=? AND part=? ORDER BY pass_no, pass_pos", (stack_id, part))
        up = [p for p in pages if p["pass_no"] == 1]
        down = [p for p in pages if p["pass_no"] == 2]
        if len(up) != len(down):
            k = sorting.locate_gap(up, down)
            near = ""
            if k is not None and k < len(up):
                ident = sorting.page_ident(up[k]) or (sorting.page_ident(up[k - 1]) if k else None)
                near = f" The faces stop matching around sheet {k + 1} of this part" + (f" ({label(*ident)})." if ident else ".")
            return [], {"kind": "count", "part": part, "up": len(up), "down": len(down),
                        "message": f"In part {part}, the first pass has {len(up)} pages and the second has {len(down)}. "
                                   f"A sheet was skipped or double-fed in one pass.{near} Scan both passes of part {part} again."}
        if st["scanner_mode"] == "one_side":
            pr = sorting.pair_passes(up, down, s.scan_second_pass_reversed)
            if pr["reversed"]:
                down = list(reversed(down))
            decisions.setdefault("pairing", {})[str(part)] = pr
        # a pass that came out upside down as a whole is turned upright
        for group in (up, down):
            turn = sorting.turned_pages(group)
            if turn:
                for p in group:
                    _rotate_page(p)
                ids = [p["id"] for p in group]
                fresh = {r["id"]: r for r in db.q(f"SELECT * FROM page WHERE id IN ({','.join('?' * len(ids))})", ids)}
                group[:] = [fresh[i] for i in ids]
        faces.extend(zip(up, down))
    db.update("stack", stack_id, {"decisions": json.dumps(decisions)})
    return faces, None


def _expected(stack_id: int, students: list[dict]) -> dict:
    """Where each student left off, as (level key, sheet): their saved position, or
    further if a package from another stack (approved or not) already goes past it."""
    out = {}
    for s in students:
        subj = levels.subject_name(s.get("subject"))
        best = (levels.key(s["level"], subj), s["next_sheet"]) if s["level"] and s.get("sheet_known", 1) else None
        for r in db.q("""SELECT p.level, MAX(p.sheet_number) n FROM page p JOIN submission sb ON sb.id=p.submission_id
                         WHERE sb.student_id=? AND (sb.stack_id IS NULL OR sb.stack_id<>?) AND p.level<>'' AND p.sheet_number IS NOT NULL
                         GROUP BY p.level""", (s["id"], stack_id)):
            nxt = next_position(levels.key(r["level"], subj), r["n"])
            if not best or linear(*nxt) > linear(*best):
                best = nxt
        out[s["id"]] = best
    return out


def pile_subject(stack_id: int, run_id: int) -> str:
    """The subject of a pile's sheets, for a student added from it."""
    r = db.one("SELECT start_idx, end_idx FROM stack_run WHERE id=? AND stack_id=?", (run_id, stack_id))
    if not r:
        return "math"
    for p in db.q("""SELECT subject, level FROM page WHERE stack_id=? AND sheet_idx BETWEEN ? AND ? AND level<>''
                     ORDER BY sheet_idx""", (stack_id, r["start_idx"], r["end_idx"])):
        return levels.guess_subject(p["level"]) or levels.subject_name(p["subject"])
    return "math"


def _students() -> list[dict]:
    rows = db.q("SELECT id, name, short_name, subject, level, next_sheet, sheet_known, workload, workload_pos FROM student WHERE active=1")
    for r in rows:
        r["workload"] = workloads.parse(_j(r["workload"], []) if (r["workload"] or "").startswith("[") else r["workload"]) if r["workload"] else []
    return rows


def _load(stack_id: int) -> tuple[dict, list[dict], dict | None]:
    st = _row(stack_id)
    faces, problem = _faces(stack_id, st)
    if problem:
        return st, [], problem
    for i, (u, d) in enumerate(faces):
        if u["sheet_idx"] != i or u["face"] != "up":
            db.update("page", u["id"], {"sheet_idx": i, "face": "up"})
        if d["sheet_idx"] != i or d["face"] != "down":
            db.update("page", d["id"], {"sheet_idx": i, "face": "down"})
        u["sheet_idx"], d["sheet_idx"] = i, i
    sheets = sorting.make_sheets(faces)
    for sh in sheets:
        db.run("UPDATE page SET corrected=? WHERE id IN (?, ?)", (sh["corrected"], sh["up"]["id"], sh["down"]["id"]))
    return _row(stack_id), sheets, None


def sort(stack_id: int) -> None:
    """Sort a freshly read stack: runs, students, packages."""
    st, sheets, problem = _load(stack_id)
    if problem:
        db.update("stack", stack_id, {"status": "blocked", "problem": json.dumps(problem), "message": "", "progress": 1})
        return
    db.update("stack", stack_id, {"problem": ""})
    db.run("DELETE FROM stack_run WHERE stack_id=?", (stack_id,))
    students = _students()
    for r in sorting.piles(sheets, students, _expected(stack_id, students)):
        db.insert("stack_run", {"stack_id": stack_id, "start_idx": r["start"], "end_idx": r["end"], "written_name": r["name"],
                                "tags": json.dumps(r["tags"]), "state": "unknown"})
    refresh(stack_id, sheets=sheets)
    db.update("stack", stack_id, {"sorted_at": time.time(), "problem": "", "message": "", "progress": 1})


def _runs(stack_id: int) -> list[dict]:
    rows = db.q("SELECT * FROM stack_run WHERE stack_id=? ORDER BY start_idx", (stack_id,))
    for r in rows:
        r["start"], r["end"], r["name"] = r["start_idx"], r["end_idx"], r["written_name"]
        r["tags"] = _j(r["tags"], [])
    return rows


def _duplicates(sheets: list[dict], decisions: dict) -> tuple[set, list[dict]]:
    """Sheets that look like the previous sheet scanned again. Returns the
    sheet positions to leave out and the open questions."""
    drop, items = set(), []
    dup = decisions.get("dup", {})
    prev = None
    for s in sheets:
        if not s["worksheet"]:
            continue
        if prev and s["ident"] == prev["ident"] and pdfio.same_picture(s["up"]["fingerprint"], prev["up"]["fingerprint"]) \
                and pdfio.same_picture(s["down"]["fingerprint"], prev["down"]["fingerprint"]):
            choice = dup.get(str(s["idx"]))
            if choice == "same":
                drop.add(s["idx"])
            elif choice != "two":
                items.append({"kind": "dup", "sheet": s["idx"], "blocking": True,
                              "message": f"Sheets {prev['idx'] + 1} and {s['idx'] + 1} look identical ({label(*s['ident'])}). "
                                         "Did the same sheet go through the scanner twice?",
                              "choices": [["same", "Same sheet, scanned twice"], ["two", "Two separate sheets"]]})
        prev = s
    return drop, items


def _already_marked(stack_id: int, sheets: list[dict], decisions: dict) -> tuple[set, list[dict]]:
    """Sheets marked and approved before, in another stack or upload."""
    skip, items = set(), []
    include = set(decisions.get("include", []))
    for s in sheets:
        if not s["worksheet"]:
            continue
        lv, n = s["ident"]
        olds = db.q("""SELECT p.fingerprint, sb.approved_at FROM page p JOIN submission sb ON sb.id=p.submission_id
                       WHERE sb.status='approved' AND (sb.stack_id IS NULL OR sb.stack_id<>?) AND p.level=? AND p.sheet_number=?
                       AND COALESCE(NULLIF(p.subject,''),'math')=?""",
                    (stack_id, levels.plain(lv), n, levels.subject_of(lv)))
        hit = next((o for o in olds if pdfio.same_picture(o["fingerprint"], s["up"]["fingerprint"])
                    or pdfio.same_picture(o["fingerprint"], s["down"]["fingerprint"])), None)
        if hit:
            if s["idx"] in include:
                continue
            skip.add(s["idx"])
            when = time.strftime("%b %d", time.localtime(hit["approved_at"])) if hit["approved_at"] else "earlier"
            items.append({"kind": "already", "sheet": s["idx"], "blocking": False,
                          "message": f"Sheet {s['idx'] + 1} ({label(lv, n)}) was already marked on {when}, so it's left out of the packages.",
                          "choices": [["include", "Mark it again"]]})
    return skip, items


def refresh(stack_id: int, sheets: list[dict] | None = None) -> None:
    """Match runs to students and rebuild packages. Raises StackError (and
    changes nothing) if that would change a package that is already approved."""
    st = _row(stack_id)
    if sheets is None:
        st, sheets, problem = _load(stack_id)
        if problem:
            raise StackError(problem["message"])
    decisions = _j(st["decisions"], {})
    students = _students()
    runs = _runs(stack_id)
    results = sorting.match_runs(runs, sheets, students, _expected(stack_id, students))
    drop, dup_items = _duplicates(sheets, decisions)
    skip, old_items = _already_marked(stack_id, sheets, decisions)
    desired = _desired_packages(runs, results, sheets, students, drop | skip, decisions)
    _check_approved(stack_id, desired)
    for r, res in zip(runs, results):
        db.update("stack_run", r["id"], {"student_id": res["student_id"], "state": res["state"], "reason": res["reason"],
                                         "suggestions": json.dumps(res["suggestions"] + ([{"new": res["new_name"]}] if res.get("new_name") else [])),
                                         "tags": json.dumps(sorted(set(r["tags"]) | set(res["tags"])))})
    _apply_packages(stack_id, desired)
    decisions["excluded"] = sorted(drop | skip)
    decisions["items"] = dup_items + old_items
    db.update("stack", stack_id, {"decisions": json.dumps(decisions), "sheet_count": len(sheets)})
    update_status(stack_id)


def _desired_packages(runs, results, sheets, students, leave_out: set, decisions: dict) -> list[dict]:
    by_student: dict[int, list[dict]] = {}
    run_tags: dict[int, set] = {}
    for r, res in zip(runs, results):
        if not res["student_id"] or res["state"] not in ("auto", "confirmed"):
            continue
        for s in sorting.run_sheets(r, sheets):
            if s["idx"] in leave_out:
                continue
            by_student.setdefault(res["student_id"], []).append(s)
            run_tags.setdefault(res["student_id"], set()).update(set(r["tags"]) | set(res["tags"]))
    stud = {s["id"]: s for s in students}
    merges = {tuple(m) for m in decisions.get("merge", [])}
    out = []
    for sid, shs in by_student.items():
        info = stud.get(sid) or {"workload": [], "workload_pos": 0}
        ordered = sorting.sheet_order(shs)
        pkgs = workloads.slice_sheets(info["workload"], [{"level": s["ident"][0], "number": s["ident"][1], "sheet": s} for s in ordered],
                                      info.get("workload_pos") or 0)
        # staff merges: a package joined to the one before it
        merged: list[dict] = []
        for p in pkgs:
            first_idx = min(x["sheet"]["idx"] for x in p["sheets"])
            if merged and (sid, first_idx) in merges:
                prev = merged[-1]
                prev["sheets"] += p["sheets"]
                prev["tags"] = [t for t in prev["tags"] if t != "part_set"] + ["merged"]
                continue
            merged.append(p)
        for p in merged:
            sh = [x["sheet"] for x in p["sheets"]]
            tags = set(p["tags"])
            for s in sh:
                if s["corrected"]:
                    tags.add("corrected")
                if s["upside_down"]:
                    tags.add("upside_down")
                if s["turned"]:
                    tags.add("turned")
            tags |= {t for t in run_tags.get(sid, set()) if t in ("name_later", "no_name", "repeat", "same_name", "reordered", "gap", "name_unclear", "split", "numbers_differ")}
            page_ids = []
            for s in sorting.sheet_order(sh):
                faces = [s["up"], s["down"]]
                faces.sort(key=lambda p: (0 if p.get("side") == "a" else 1 if p.get("side") == "b" else 2, 0 if p is s["up"] else 1))
                for f in faces:
                    if f.get("blank") and not db.one("SELECT 1 FROM question WHERE page_id=? LIMIT 1", (f["id"],)):
                        continue
                    page_ids.append(f["id"])
            out.append({"student_id": sid, "page_ids": page_ids, "sheets": sh, "level": p["level"], "first": p["first"],
                        "count": len({(s["ident"][0], s["ident"][1]) for s in sh}), "tags": sorted(tags), "missing": p["missing"],
                        "index": p["index"], "stack_pos": min(s["idx"] for s in sh)})
    out.sort(key=lambda p: p["stack_pos"])
    return out


def _check_approved(stack_id: int, desired: list[dict]) -> None:
    want = {(p["student_id"], frozenset(p["page_ids"])) for p in desired}
    for e in db.q("SELECT s.id, s.student_id, s.status, s.level, s.first_sheet, st.name FROM submission s JOIN student st ON st.id=s.student_id "
                  "WHERE s.stack_id=? AND s.status='approved'", (stack_id,)):
        ids = frozenset(r["id"] for r in db.q("SELECT id FROM page WHERE submission_id=?", (e["id"],)))
        if (e["student_id"], ids) not in want:
            raise StackError(f"{e['name']}'s package {e['level'] or ''} {e['first_sheet'] or ''} is already approved. "
                             "Reopen it before changing how this stack is sorted.".replace("  ", " "))


def _apply_packages(stack_id: int, desired: list[dict]) -> None:
    from . import submissions
    existing = db.q("SELECT id, student_id, status FROM submission WHERE stack_id=?", (stack_id,))
    have = {}
    for e in existing:
        ids = frozenset(r["id"] for r in db.q("SELECT id FROM page WHERE submission_id=?", (e["id"],)))
        have[(e["student_id"], ids)] = e
    keep = set()
    for p in desired:
        key = (p["student_id"], frozenset(p["page_ids"]))
        if key in have:
            e = have[key]
            keep.add(e["id"])
            db.update("submission", e["id"], {"tags": json.dumps(p["tags"] + [f"missing:{n}" for n in p["missing"]]),
                                              "stack_pos": p["stack_pos"], "workload_index": p["index"]})
            p["_id"] = e["id"]
    for e in existing:
        if e["id"] not in keep:
            db.run("UPDATE page SET submission_id=NULL WHERE submission_id=?", (e["id"],))
            db.run("UPDATE question SET submission_id=NULL WHERE submission_id=?", (e["id"],))
            db.run("DELETE FROM submission WHERE id=?", (e["id"],))
            (config.dirs()["corrections"] / f"corrections_{e['id']}.pdf").unlink(missing_ok=True)
    st = _row(stack_id)
    for p in desired:
        if p.get("_id"):
            continue
        sid = db.insert("submission", {
            "student_id": p["student_id"], "kind": "package", "stack_id": stack_id, "stack_pos": p["stack_pos"],
            "level": levels.plain(p["level"]), "first_sheet": p["first"], "sheet_count": p["count"], "page_count": len(p["page_ids"]),
            "filename": f"Stack {stack_id}", "pdf_path": "", "status": "graded", "message": "", "created_at": st["created_at"],
            "graded_at": time.time(), "model": config.get_settings().gemini_model, "summary": "{}",
            "tags": json.dumps(p["tags"] + [f"missing:{n}" for n in p["missing"]]), "workload_index": p["index"]})
        for no, pid in enumerate(p["page_ids"], start=1):
            db.run("UPDATE page SET submission_id=?, page_no=? WHERE id=?", (sid, no, pid))
            db.run("UPDATE question SET submission_id=? WHERE page_id=?", (sid, pid))
        pages = db.q("SELECT * FROM page WHERE submission_id=? ORDER BY page_no", (sid,))
        m = submissions.total_minutes(pages)
        db.update("submission", sid, {"minutes": m, "minutes_source": "worksheet" if m is not None else ""})
        submissions._rescore(sid)
        pending = db.one("SELECT COUNT(*) n FROM question WHERE submission_id=? AND needs_review=1 AND reviewed_at IS NULL", (sid,))["n"]
        db.update("submission", sid, {"status": "needs_review" if pending else "graded"})
        db.log_event(sid, "packaged", stack=stack_id)


def update_status(stack_id: int) -> None:
    st = db.one("SELECT status, problem, decisions, printed_at FROM stack WHERE id=?", (stack_id,))
    if not st or st["status"] in ("uploading", "reading", "failed") or st["problem"]:
        return
    open_runs = db.one("SELECT COUNT(*) n FROM stack_run WHERE stack_id=? AND state IN ('unsure','unknown')", (stack_id,))["n"]
    blocking = [i for i in _j(st["decisions"], {}).get("items", []) if i.get("blocking")]
    subs = db.q("SELECT status, reviewed_at FROM submission WHERE stack_id=?", (stack_id,))
    if open_runs or blocking:
        status = "sort"
    elif not subs:
        status = "empty"  # nothing in it is a Kumon worksheet
    elif subs and all(s["status"] == "approved" for s in subs) and st["printed_at"]:
        status = "printed"
    elif subs and all(s["status"] == "approved" or s["reviewed_at"] for s in subs):
        status = "ready"  # every workbook reviewed: Print marking
    else:
        status = "review"
    if status != st["status"]:
        db.update("stack", stack_id, {"status": status})


def summarize(stack_id: int) -> None:
    """Write every package's summary."""
    from . import submissions
    subs = [submissions.get(s["id"]) for s in db.q("SELECT id, summary FROM submission WHERE stack_id=? AND status<>'approved'", (stack_id,))
            if not _j(s["summary"], {}).get("headline")]
    # one request for the whole stack (fewer requests is what the free tier limits)
    for sub, res in zip(subs, ai.summarize_many([(sub["student_name"], sub["pages"]) for sub in subs])):
        if not isinstance(res, Exception) and db.one("SELECT id FROM submission WHERE id=?", (sub["id"],)):
            db.update("submission", sub["id"], {"summary": json.dumps(res)})


# ------------------------------------------------------------------ staff actions


def _guard(stack_id: int) -> dict:
    st = _row(stack_id)
    if st["status"] not in SORTED:
        raise StackError("Wait for the stack to finish reading")
    return st


def _with_rollback(stack_id: int, change) -> dict:
    """Apply a change to runs/decisions, re-sort, and undo the change if the
    re-sort is refused (it would alter an approved package)."""
    runs_before = db.q("SELECT * FROM stack_run WHERE stack_id=?", (stack_id,))
    dec_before = _row(stack_id)["decisions"]
    change()
    try:
        refresh(stack_id)
    except StackError:
        db.run("DELETE FROM stack_run WHERE stack_id=?", (stack_id,))
        for r in runs_before:
            db.insert("stack_run", r)
        db.update("stack", stack_id, {"decisions": dec_before})
        raise
    _queue_summaries(stack_id)
    return get(stack_id)


def _queue_summaries(stack_id: int) -> None:
    from . import submissions
    if db.one("SELECT 1 FROM submission WHERE stack_id=? AND status<>'approved' AND (summary='{}' OR summary='' OR summary IS NULL) LIMIT 1", (stack_id,)):
        submissions.enqueue_job("summaries", stack_id)


def assign(stack_id: int, run_id: int, student_id: int | None) -> dict:
    _guard(stack_id)
    r = db.one("SELECT * FROM stack_run WHERE id=? AND stack_id=?", (run_id, stack_id))
    if not r:
        raise StackError("That pile isn't part of this stack")
    if student_id is not None:
        st = db.one("SELECT id, subject FROM student WHERE id=?", (student_id,))
        if not st:
            raise StackError("Student not found")
        subj = pile_subject(stack_id, run_id)
        if levels.subject_name(st["subject"]) != subj:
            raise StackError(f"These are {subj.title()} sheets. Choose the student's {subj.title()} profile.")
    return _with_rollback(stack_id, lambda: db.update("stack_run", run_id, {"student_id": student_id, "state": "confirmed" if student_id else "unknown"}))


def split(stack_id: int, sheet_idx: int) -> dict:
    """Start a new pile at this sheet."""
    _guard(stack_id)
    r = db.one("SELECT * FROM stack_run WHERE stack_id=? AND start_idx<? AND end_idx>=?", (stack_id, sheet_idx, sheet_idx))
    if not r:
        if db.one("SELECT 1 FROM stack_run WHERE stack_id=? AND start_idx=?", (stack_id, sheet_idx)):
            raise StackError("A pile already starts at this sheet")
        raise StackError("That sheet isn't in a pile")

    def change():
        db.update("stack_run", r["id"], {"end_idx": sheet_idx - 1})
        db.insert("stack_run", {"stack_id": stack_id, "start_idx": sheet_idx, "end_idx": r["end_idx"], "written_name": "",
                                "state": "unknown", "tags": "[]"})
    return _with_rollback(stack_id, change)


def join_previous(stack_id: int, run_id: int) -> dict:
    """Join a pile to the pile before it."""
    _guard(stack_id)
    r = db.one("SELECT * FROM stack_run WHERE id=? AND stack_id=?", (run_id, stack_id))
    if not r:
        raise StackError("That pile isn't part of this stack")
    prev = db.one("SELECT * FROM stack_run WHERE stack_id=? AND end_idx<? ORDER BY end_idx DESC LIMIT 1", (stack_id, r["start_idx"]))
    if not prev:
        raise StackError("This is the first pile in the stack")

    def change():
        keep_student = prev["student_id"] if prev["student_id"] else r["student_id"]
        state = "confirmed" if keep_student else "unknown"
        db.update("stack_run", prev["id"], {"end_idx": r["end_idx"], "student_id": keep_student, "state": state})
        db.run("DELETE FROM stack_run WHERE id=?", (run_id,))
    return _with_rollback(stack_id, change)


def decide(stack_id: int, kind: str, sheet_idx: int, choice: str) -> dict:
    _guard(stack_id)

    def change():
        d = _j(_row(stack_id)["decisions"], {})
        if kind == "dup" and choice in ("same", "two"):
            d.setdefault("dup", {})[str(sheet_idx)] = choice
        elif kind == "already" and choice == "include":
            d["include"] = sorted(set(d.get("include", [])) | {sheet_idx})
        else:
            raise StackError("Unknown choice")
        db.update("stack", stack_id, {"decisions": json.dumps(d)})
    return _with_rollback(stack_id, change)


def merge_package(stack_id: int, package_id: int) -> dict:
    """Join a package (usually a part set) to the same student's package before it."""
    _guard(stack_id)
    p = db.one("SELECT id, student_id FROM submission WHERE id=? AND stack_id=?", (package_id, stack_id))
    if not p:
        raise StackError("That package isn't part of this stack")
    first_idx = db.one("SELECT MIN(sheet_idx) i FROM page WHERE submission_id=?", (package_id,))["i"]
    if not db.one("SELECT 1 FROM submission s WHERE s.stack_id=? AND s.student_id=? AND s.id<>? AND "
                  "(SELECT MIN(sheet_idx) FROM page WHERE submission_id=s.id) < ?", (stack_id, p["student_id"], package_id, first_idx)):
        raise StackError("There's no earlier package for this student in this stack to join")

    def change():
        d = _j(_row(stack_id)["decisions"], {})
        d["merge"] = [m for m in d.get("merge", []) if m != [p["student_id"], first_idx]] + [[p["student_id"], first_idx]]
        db.update("stack", stack_id, {"decisions": json.dumps(d)})
    return _with_rollback(stack_id, change)


def print_marking(stack_id: int, account_id: int | None, top: str, face: str) -> dict:
    """The stack has been checked: approve every package and build (and send) the print file."""
    from . import devices, submissions
    _guard(stack_id)
    info = get(stack_id)
    if info["status"] in ("uploading", "reading", "sorting"):
        raise StackError("The stack is still being read.")
    if info["problem"] or any(i.get("blocking") for i in info["items"]):
        raise StackError("Settle the Sort out list first.")
    if not info["packages"]:
        raise StackError("There are no packages to print.")
    if any(p["status"] in ("failed", "queued", "grading", "uploaded") for p in info["packages"]):
        raise StackError("Some packages couldn't be marked. Mark them again first.")
    if any(p["status"] != "approved" and not p["reviewed_at"] for p in info["packages"]):
        raise StackError("Review every workbook first.")
    for p in info["packages"]:
        if p["status"] in ("graded", "needs_review"):
            submissions.approve(p["id"], None, account_id)
    res = print_files(stack_id, top, face)
    out = {"sheets": res["sheets"], "files": res["files"], "printed": False}
    s = config.get_settings()
    if devices.printer_ready():
        if s.print_mode == "duplex":
            devices.print_pdfs([path for _, path in res["files"]], duplex=True)
            out["printed"] = True
        else:  # one side at a time: the first side now, the second after the stack is turned over
            devices.print_pdfs([res["files"][0][1]], duplex=False)
            out["printed"] = "first"
    if out["printed"] is True or not devices.printer_ready():
        db.update("stack", stack_id, {"printed_at": time.time()})
        update_status(stack_id)
    return out


def print_second_side(stack_id: int, top: str, face: str) -> dict:
    from . import devices
    res = print_files(stack_id, top, face)
    devices.print_pdfs([res["files"][-1][1]], duplex=False)
    db.update("stack", stack_id, {"printed_at": time.time()})
    update_status(stack_id)
    return {"sheets": res["sheets"], "printed": True}


FLAG_TAGS = {"corrected", "part_set", "missing", "name_later", "no_name", "same_name", "reordered", "gap", "name_unclear", "numbers_differ"}


def mark_printed(stack_id: int) -> dict:
    st = _guard(stack_id)
    db.update("stack", stack_id, {"printed_at": time.time()})
    update_status(stack_id)
    return get(stack_id)


def delete(stack_id: int) -> None:
    from . import submissions
    st = db.one("SELECT * FROM stack WHERE id=?", (stack_id,))
    if not st:
        return
    if submissions.busy_job("stack", stack_id):
        raise StackError("Wait for the stack to finish reading before deleting it")
    for s in db.q("SELECT id FROM submission WHERE stack_id=?", (stack_id,)):
        (config.dirs()["corrections"] / f"corrections_{s['id']}.pdf").unlink(missing_ok=True)
    db.run("DELETE FROM submission WHERE stack_id=?", (stack_id,))
    db.run("DELETE FROM stack WHERE id=?", (stack_id,))
    shutil.rmtree(config.dirs()["pages"] / f"stack_{stack_id}", ignore_errors=True)
    for f in _j(st["files"], []):
        Path(f["path"]).unlink(missing_ok=True)
    for f in config.dirs()["corrections"].glob(f"stack_{stack_id}_*.pdf"):
        f.unlink(missing_ok=True)


# ------------------------------------------------------------------ reading out


COLORS = 8


def get(stack_id: int) -> dict:
    from . import submissions
    st = _row(stack_id)
    out = {k: st[k] for k in ("id", "created_at", "scanner_mode", "status", "page_count", "sheet_count", "progress", "message",
                              "error", "started_at", "sorted_at", "printed_at")}
    out["problem"] = _j(st["problem"], {}) or None
    decisions = _j(st["decisions"], {})
    out["parts"] = [{"part": p, "passes": sorted(passes)} for p, passes in sorted(_parts(st).items())]
    out["files"] = [{k: f[k] for k in ("part", "pass", "filename", "pages")} for f in _j(st["files"], [])]
    out["queue_position"] = submissions.queue_position_job("stack", stack_id) if st["status"] == "reading" else None
    pages = db.q("""SELECT id, part, pass_no, pass_pos, sheet_idx, face, status, level, sheet_number, side, sheet_label, blank,
                           upside_down, written_name, own_name, corrected, submission_id, width, height
                    FROM page WHERE stack_id=? ORDER BY part, pass_no, pass_pos""", (stack_id,))
    out["pages_read"] = sum(1 for p in pages if p["status"] == "graded")
    out["page_thumbs"] = [{"id": p["id"], "status": p["status"]} for p in pages]
    students = {s["id"]: s for s in db.q("SELECT id, name, short_name, subject, level, next_sheet FROM student")}
    runs = _runs(stack_id) if st["status"] in SORTED or st["status"] == "blocked" else []
    run_out = []
    color_of: dict = {}
    for r in runs:
        sid = r["student_id"]
        if sid and sid not in color_of:
            color_of[sid] = len(color_of) % COLORS
        sugg = []
        for x in _j(r["suggestions"], []):
            if isinstance(x, dict) and x.get("new"):
                sugg.append({"new": x["new"]})
            elif x in students:
                sugg.append({"id": x, "name": students[x]["name"]})
        run_out.append({"id": r["id"], "start": r["start"], "end": r["end"], "student_id": sid,
                        "student_name": students.get(sid, {}).get("name") if sid else None,
                        "student_subject": levels.subject_name(students.get(sid, {}).get("subject")) if sid else None, "state": r["state"],
                        "written_name": r["written_name"], "reason": r["reason"], "suggestions": sugg, "tags": r["tags"],
                        "color": color_of.get(sid), "subject": pile_subject(stack_id, r["id"])})
    out["runs"] = run_out
    excluded = set(decisions.get("excluded", []))
    sheets: dict[int, dict] = {}
    for p in pages:
        if p["sheet_idx"] is None:
            continue
        sh = sheets.setdefault(p["sheet_idx"], {"idx": p["sheet_idx"], "part": p["part"], "up": None, "down": None})
        sh[p["face"] or "up"] = {k: p[k] for k in ("id", "level", "sheet_number", "side", "sheet_label", "blank", "upside_down",
                                                   "written_name", "corrected", "submission_id", "width", "height")}
    sheet_list = []
    for i in sorted(sheets):
        sh = sheets[i]
        u, d = sh["up"] or {}, sh["down"] or {}
        run = next((r for r in run_out if r["start"] <= i <= r["end"]), None)
        main = u if u.get("side") == "a" or not d.get("side") == "a" else d
        tags = []
        if u.get("corrected"):
            tags.append("corrected")
        if u.get("upside_down") and not u.get("blank"):
            tags.append("upside_down")
        if u.get("side") == "b" and d.get("side") == "a":
            tags.append("turned")
        if u.get("blank") and d.get("blank"):
            tags.append("blank")
        elif not (u.get("level") or d.get("level")):
            tags.append("not_worksheet")
        if i in excluded:
            tags.append("left_out")
        lv, num = main.get("level") or "", main.get("sheet_number")
        sh.update({"label": label(lv, num) if lv and num else (str(num) if num else ""), "name": u.get("written_name") or d.get("written_name") or u.get("own_name") or d.get("own_name") or "",
                   "run_id": run["id"] if run else None, "tags": tags,
                   "package_id": u.get("submission_id") or d.get("submission_id")})
        sheet_list.append(sh)
    out["sheets"] = sheet_list
    items = []
    if out["problem"]:
        items.append({"kind": "count", "blocking": True, "message": out["problem"]["message"], "part": out["problem"].get("part")})
    for r in run_out:
        if r["state"] in ("unsure", "unknown"):
            items.append({"kind": "run", "blocking": True, "run_id": r["id"], "message": r["reason"] or "Who does this pile belong to?",
                          "suggestions": r["suggestions"], "start": r["start"], "end": r["end"]})
    items += decisions.get("items", [])
    out["items"] = items
    out["packages"] = db.q("""SELECT s.id, s.student_id, st.name student_name, st.subject student_subject, s.level, s.first_sheet, s.sheet_count, s.page_count, s.status,
                                     s.score, s.max_score, s.minutes, s.grades, s.tags, s.stack_pos, s.created_at, s.graded_at, s.approved_at, s.reviewed_at,
                                     (SELECT COUNT(*) FROM question q WHERE q.submission_id=s.id AND q.needs_review=1 AND q.reviewed_at IS NULL) pending_review
                              FROM submission s JOIN student st ON st.id=s.student_id WHERE s.stack_id=? ORDER BY s.stack_pos, s.id""", (stack_id,))
    for p in out["packages"]:
        p["grades"] = _j(p["grades"], [])
        p["tags"] = _j(p["tags"], [])
        p["color"] = color_of.get(p["student_id"])
    pk = out["packages"]
    out["counts"] = {"sheets": len(sheet_list), "students": len({p["student_id"] for p in pk}), "packages": len(pk),
                     "to_review": sum(1 for p in pk if p["status"] in ("needs_review", "graded") and not p["reviewed_at"]),
                     "approved": sum(1 for p in pk if p["status"] == "approved"),
                     "clean": sum(1 for p in pk if p["status"] == "graded" and not any(t in FLAG_TAGS or t.startswith("missing:") for t in p["tags"]))}
    out["can_print"], out["print_reason"] = _printable(out)
    out["print_guide"] = print_guide(out)
    out["pairing"] = decisions.get("pairing", {})
    return out


def _printable(s: dict) -> tuple[bool, str]:
    if s["status"] in ("uploading", "reading", "sorting", "failed"):
        return False, "The stack is still being read."
    if s["problem"]:
        return False, "The two scanner passes don't match yet."
    if any(i.get("blocking") for i in s["items"]):
        return False, "Settle the Sort out list first."
    if not s["packages"]:
        return False, "There are no packages to print."
    if any(p["status"] in ("failed", "queued", "grading", "uploaded") for p in s["packages"]):
        return False, "Some packages couldn't be marked. Mark them again first."
    if any(p["status"] != "approved" and not p["reviewed_at"] for p in s["packages"]):
        return False, "Review every workbook first."
    return True, ""


def print_guide(s: dict) -> dict:
    runs = [r for r in s.get("runs", []) if r.get("student_name")]
    first = runs[0] if runs else None
    last = runs[-1] if runs else None
    sheets = s.get("sheets", [])
    return {"first_student": first["student_name"] if first else "", "last_student": last["student_name"] if last else "",
            "first_sheet": sheets[0]["label"] if sheets else "", "last_sheet": sheets[-1]["label"] if sheets else "",
            "sheet_count": len(sheets)}


def list_all(limit: int = 100) -> list[dict]:
    rows = db.q("SELECT id, created_at, status, page_count, sheet_count, scanner_mode, printed_at, progress, message FROM stack ORDER BY id DESC LIMIT ?", (limit,))
    for r in rows:
        c = db.one("""SELECT COUNT(*) packages, COUNT(DISTINCT student_id) students,
                             SUM(CASE WHEN status IN ('needs_review','graded') THEN 1 ELSE 0 END) to_review,
                             SUM(CASE WHEN status='approved' THEN 1 ELSE 0 END) approved FROM submission WHERE stack_id=?""", (r["id"],))
        r.update({k: c[k] or 0 for k in ("packages", "students", "to_review", "approved")})
        r["open_items"] = db.one("SELECT COUNT(*) n FROM stack_run WHERE stack_id=? AND state IN ('unsure','unknown')", (r["id"],))["n"]
        names = db.q("SELECT DISTINCT st.name FROM submission s JOIN student st ON st.id=s.student_id WHERE s.stack_id=? ORDER BY s.stack_pos LIMIT 4", (r["id"],))
        r["names"] = [n["name"] for n in names]
    return rows


# ------------------------------------------------------------------ printing


def print_sheets(stack_id: int, package_ids: list[int] | None = None, skip_packages: list[int] | None = None) -> list[dict]:
    """Physical sheets in scan order for printing, each with the marks for its
    two faces. Sheets scanned twice by mistake are left out (they don't exist
    on paper); every other sheet is kept, with empty faces where there is
    nothing to print, so the paper and the print file stay in step."""
    from . import submissions
    st = _row(stack_id)
    decisions = _j(st["decisions"], {})
    drop = {int(k) for k, v in decisions.get("dup", {}).items() if v == "same"}
    marks: dict[int, list] = {}
    pkgs = package_ids if package_ids is not None else [s["id"] for s in db.q("SELECT id FROM submission WHERE stack_id=?", (stack_id,))
                                                        if s["id"] not in set(skip_packages or [])]
    for pid in pkgs:
        sub = submissions.get(pid)
        if sub.get("stack_id") != stack_id:
            raise StackError("That package isn't part of this stack")
        for p in sub["pages"]:
            marks[p["id"]] = p["marks"]
    pages = db.q("SELECT id, sheet_idx, face, width, height, width_pt, height_pt, submission_id FROM page WHERE stack_id=? AND sheet_idx IS NOT NULL ORDER BY sheet_idx", (stack_id,))
    by_sheet: dict[int, dict] = {}
    for p in pages:
        by_sheet.setdefault(p["sheet_idx"], {})[p["face"]] = p
    out = []
    wanted = None
    if package_ids is not None:  # a reprint: only these packages' sheets go in the tray
        wanted = {p["sheet_idx"] for p in pages if p["submission_id"] in set(package_ids)}
    pulled = {p["sheet_idx"] for p in pages if p["submission_id"] in set(skip_packages or [])}
    for i in sorted(by_sheet):
        if i in drop or i in pulled or (wanted is not None and i not in wanted):
            continue
        f = by_sheet[i]
        out.append({"idx": i, "up": f.get("up"), "down": f.get("down"),
                    "up_marks": marks.get(f["up"]["id"], []) if f.get("up") else [],
                    "down_marks": marks.get(f["down"]["id"], []) if f.get("down") else []})
    return out


def print_files(stack_id: int, top: str, face: str, package_ids: list[int] | None = None, finished_only: bool = False) -> dict:
    """Build the print file(s). Returns {"files": [(name, path)], "pull_out": [...]}"""
    s = config.get_settings()
    if top not in ("first", "last") or face not in ("down", "up"):
        raise StackError("Say how the stack sits in the tray")
    pull, skip = [], None
    if finished_only:
        by_student: dict = {}
        for p in db.q("""SELECT s.id, s.student_id, s.status, st.name FROM submission s JOIN student st ON st.id=s.student_id
                         WHERE s.stack_id=? ORDER BY s.stack_pos""", (stack_id,)):
            by_student.setdefault(p["student_id"], []).append(p)
        unfinished = [ps for ps in by_student.values() if any(x["status"] != "approved" for x in ps)]
        if len(unfinished) == len(by_student):
            raise StackError("No student in this stack has every package approved yet")
        skip = [x["id"] for ps in unfinished for x in ps]
        for ps in unfinished:
            idx = [r["sheet_idx"] for r in db.q(f"SELECT sheet_idx FROM page WHERE submission_id IN ({','.join('?' * len(ps))})", [x["id"] for x in ps])]
            if idx:
                pull.append({"name": ps[0]["name"], "first": min(idx) + 1, "last": max(idx) + 1})
        info = get(stack_id)
        if info["problem"] or any(i.get("blocking") for i in info["items"]):
            raise StackError("Settle the Sort out list first.")
    elif package_ids is None:
        info = get(stack_id)
        if not info["can_print"]:
            raise StackError(info["print_reason"])
    sheets = print_sheets(stack_id, package_ids, skip)
    if not sheets:
        raise StackError("There's nothing to print")
    config.update_settings({"load_top": top, "load_face": face})
    plan = corrections.plan_print(sheets, top, face, s)
    name = f"stack_{stack_id}" + (f"_pk{'-'.join(map(str, package_ids))}" if package_ids and not finished_only else "") + ("_finished" if finished_only else "")
    paths = corrections.build_print(plan, config.dirs()["corrections"], name, s)
    return {"files": paths, "pull_out": pull, "sheets": len(sheets)}
