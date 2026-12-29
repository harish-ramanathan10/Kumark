"""Students and their progress."""
from __future__ import annotations

import json
import time

from . import ai, db, levels, sorting, workloads


def _subject(v) -> str:
    v = str(v or "math").strip().lower()
    if v not in levels.SUBJECTS:
        raise ValueError("Subject must be Math or Reading")
    return v


def _level(v, subject: str = "math") -> str:
    raw = str(v or "").strip()
    if not raw:
        return ""
    lv = levels.normalize(raw, subject)
    if not lv:
        raise ValueError(f"'{raw}' isn't a Kumon {'Reading' if subject == 'reading' else 'Math'} level")
    return lv


def _avg(vals):
    vals = [v for v in vals if v is not None]
    return round(sum(vals) / len(vals), 1) if vals else None


def _pct(score, total):
    return round(100 * score / total, 1) if total else None


def _decorate(r: dict) -> dict:
    try:
        w = workloads.parse(json.loads(r.get("workload") or "[]"))
    except (ValueError, TypeError, json.JSONDecodeError):
        w = []
    r["workload"] = w
    r["workload_label"] = workloads.describe(w)
    r["write_name"] = sorting.short_name(r)
    r["subject"] = levels.subject_name(r.get("subject"))
    r["next_packages"] = workloads.preview(w, levels.key(r.get("level") or "", r["subject"]), r.get("next_sheet") or 0, r.get("workload_pos") or 0)
    return r


def name_clashes(name: str, short: str, exclude_id: int | None = None, subject: str = "math") -> list[str]:
    """Other students in the same subject whose written name would read the same."""
    me = sorting.short_name({"name": name, "short_name": short})
    out = []
    for o in db.q("SELECT id, name, short_name, subject FROM student WHERE active=1"):
        if o["id"] == exclude_id or levels.subject_name(o["subject"]) != levels.subject_name(subject):
            continue
        if sorting.name_score(me, o) >= 0.85 and sorting.name_score(sorting.short_name(o), {"name": name, "short_name": short}) >= 0.85:
            out.append(o["name"])
    return out


def list_all(include_archived: bool = False) -> list[dict]:
    rows = db.q("SELECT * FROM student" + ("" if include_archived else " WHERE active=1") + " ORDER BY name COLLATE NOCASE")
    for r in rows:
        _decorate(r)
        subs = db.q("""SELECT score, max_score, created_at FROM submission WHERE student_id=? AND status IN ('graded','needs_review','approved')
                       ORDER BY id DESC LIMIT 8""", (r["id"],))
        r["trend"] = [_pct(s["score"], s["max_score"]) for s in reversed(subs)]
        r["last_score"] = r["trend"][-1] if r["trend"] else None
        r["avg_score"] = round(sum(x for x in r["trend"] if x is not None) / len(r["trend"]), 1) if r["trend"] else None
        r["worksheets"] = db.one("SELECT COUNT(*) n FROM submission WHERE student_id=?", (r["id"],))["n"]
        r["last_at"] = subs[0]["created_at"] if subs else None
    return rows


def get(student_id: int) -> dict | None:
    s = db.one("SELECT * FROM student WHERE id=?", (student_id,))
    if not s:
        return None
    _decorate(s)
    s["clashes"] = name_clashes(s["name"], s.get("short_name") or "", s["id"], s["subject"])
    subs = db.q("""SELECT id, student_id, level, first_sheet, sheet_count, page_count, status, score, max_score, minutes, created_at, grades,
                          filename, kind, stack_id, tags, (SELECT COUNT(*) FROM question q WHERE q.submission_id=submission.id AND q.needs_review=1
                          AND q.reviewed_at IS NULL) pending_review
                   FROM submission WHERE student_id=? ORDER BY id DESC""", (student_id,))
    for x in subs:
        x["pct"] = _pct(x["score"], x["max_score"])
        for k in ("grades", "tags"):
            try:
                x[k] = json.loads(x[k] or "[]")
            except (ValueError, TypeError):
                x[k] = []
    s["submissions"] = subs
    from . import overview
    s["summary"], s["summary_pending"] = overview.summary(student_id)
    done = [x for x in subs if x["status"] in ("graded", "needs_review", "approved")]
    s["trend"] = [{"id": x["id"], "pct": x["pct"], "at": x["created_at"], "label": f"{x['level'] or ''} {x['first_sheet'] or ''}".strip(),
                   "per_sheet": round(x["minutes"] / (x["sheet_count"] or 1), 1) if x["minutes"] else None} for x in reversed(done[:20])]
    s["skills"] = db.q(
        """SELECT COALESCE(NULLIF(q.skill,''),'Other') skill, COUNT(*) n, SUM(q.mark) marks
           FROM question q JOIN submission sb ON sb.id=q.submission_id
           WHERE sb.student_id=? GROUP BY 1 ORDER BY n DESC LIMIT 12""", (student_id,))
    for k in s["skills"]:
        k["pct"] = _pct(k["marks"], k["n"])
    s["recent_mistakes"] = db.q(
        """SELECT q.number, q.question_text, q.student_answer, q.correct_answer, q.mark, q.skill, p.sheet_label, q.submission_id
           FROM question q JOIN page p ON p.id=q.page_id JOIN submission sb ON sb.id=q.submission_id
           WHERE sb.student_id=? AND q.mark<1 ORDER BY q.id DESC LIMIT 10""", (student_id,))
    tot = db.one("""SELECT COUNT(*) n, COALESCE(SUM(page_count),0) pages FROM submission WHERE student_id=?""", (student_id,))
    s["stats"] = {"worksheets": tot["n"], "pages": tot["pages"],
                  "avg": round(sum(x["pct"] for x in done if x["pct"] is not None) / len(done), 1) if done else None,
                  "best": max((x["pct"] for x in done if x["pct"] is not None), default=None),
                  "min_per_sheet": _avg([x["minutes"] / (x["sheet_count"] or 1) for x in done if x["minutes"]])}
    return s


def _int(v, default):
    try:
        return max(1, int(float(v)))
    except (TypeError, ValueError):
        return default


def _short(v) -> str:
    return ai.clean_name(v)[:30]


def create(data: dict) -> dict:
    name = str(data.get("name", "")).strip()
    if not name:
        raise ValueError("Name is required")
    subject = _subject(data.get("subject"))
    sid = db.insert("student", {
        "name": name[:80], "grade": "", "subject": subject,
        "level": _level(data.get("level"), subject), "next_sheet": _int(data.get("next_sheet"), 1),
        "sheet_known": 1 if str(data.get("next_sheet") or "").strip() else 0,  # learnt from their first stack otherwise
        "notes": str(data.get("notes", ""))[:2000], "active": 1, "created_at": time.time(),
        "short_name": _short(data.get("short_name")), "workload": json.dumps(workloads.parse(data["workload"]) if "workload" in data else [10]), "workload_pos": 0,
    })
    return get(sid)


def update(student_id: int, data: dict) -> dict | None:
    allowed = {}
    row = db.one("SELECT subject, level FROM student WHERE id=?", (student_id,))
    if not row:
        raise ValueError("Student not found")
    subject = _subject(data["subject"]) if "subject" in data else levels.subject_name(row["subject"])
    if subject != levels.subject_name(row["subject"]):
        allowed["subject"] = subject
        allowed["sheet_known"] = 0  # another subject: their place in it is learnt from the next stack
        if "level" not in data and row["level"] and not levels.normalize(row["level"], subject):
            allowed["level"] = ""
    for k in ("name", "level", "next_sheet", "notes", "active", "short_name", "workload"):
        if k in data:
            v = data[k]
            if k == "level":
                v = _level(v, subject)
            elif k == "short_name":
                v = _short(v)
            elif k == "workload":
                v = json.dumps(workloads.parse(v))
            elif k == "next_sheet":
                v = _int(v, 1)
            elif k == "active":
                v = 1 if v in (1, True, "1", "true") else 0
            else:
                v = str(v)
            allowed[k] = v
    if "next_sheet" in allowed:
        allowed["sheet_known"] = 1
    elif "level" in allowed and "subject" not in allowed:
        cur = db.one("SELECT level FROM student WHERE id=?", (student_id,))
        if cur and cur["level"] != allowed["level"]:
            allowed["sheet_known"] = 0  # a new level: where in it is learnt from the next stack
    if "name" in allowed:
        allowed["name"] = allowed["name"].strip()[:80]
        if not allowed["name"]:
            raise ValueError("Name is required")
    cur = db.one("SELECT workload FROM student WHERE id=?", (student_id,))
    if not cur:
        raise ValueError("Student not found")
    if "workload" in allowed and allowed["workload"] != (cur["workload"] or "[]"):
        allowed["workload_pos"] = 0  # a new workload starts from its first set
    db.update("student", student_id, allowed)
    return get(student_id)


def delete(student_id: int) -> None:
    from . import config, stacks, submissions
    touched = set()
    for s in db.q("SELECT id, kind, stack_id FROM submission WHERE student_id=?", (student_id,)):
        if s["kind"] == "package" and s["stack_id"]:
            db.run("UPDATE page SET submission_id=NULL WHERE submission_id=?", (s["id"],))
            db.run("UPDATE question SET submission_id=NULL WHERE submission_id=?", (s["id"],))
            db.run("DELETE FROM submission WHERE id=?", (s["id"],))
            (config.dirs()["corrections"] / f"corrections_{s['id']}.pdf").unlink(missing_ok=True)
            touched.add(s["stack_id"])
        else:
            submissions.delete(s["id"])
    db.run("DELETE FROM student WHERE id=?", (student_id,))
    for st in touched:  # their piles go back to the Sort out list
        db.run("UPDATE stack_run SET state='unknown', student_id=NULL WHERE stack_id=? AND student_id IS NULL AND state IN ('auto','confirmed')", (st,))
        try:
            stacks.refresh(st)
        except stacks.StackError:
            pass
