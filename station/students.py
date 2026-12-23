"""Students and their progress."""
from __future__ import annotations

import time

from . import ai, db


def _level(v) -> str:
    raw = str(v or "").strip()
    if not raw:
        return ""
    lv = ai.clean_level(raw)
    if not lv:
        raise ValueError(f"'{raw}' isn't a Kumon level")
    return lv


def _avg(vals):
    vals = [v for v in vals if v is not None]
    return round(sum(vals) / len(vals), 1) if vals else None


def _pct(score, total):
    return round(100 * score / total, 1) if total else None


def list_all(include_archived: bool = False) -> list[dict]:
    rows = db.q("SELECT * FROM student" + ("" if include_archived else " WHERE active=1") + " ORDER BY name COLLATE NOCASE")
    for r in rows:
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
    subs = db.q("""SELECT id, student_id, level, first_sheet, sheet_count, page_count, status, score, max_score, minutes, created_at, grades,
                          filename, (SELECT COUNT(*) FROM question q WHERE q.submission_id=submission.id AND q.needs_review=1
                          AND q.reviewed_at IS NULL) pending_review
                   FROM submission WHERE student_id=? ORDER BY id DESC""", (student_id,))
    import json
    for x in subs:
        x["pct"] = _pct(x["score"], x["max_score"])
        try:
            x["grades"] = json.loads(x["grades"] or "[]")
        except (ValueError, TypeError):
            x["grades"] = []
    s["submissions"] = subs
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


def create(data: dict) -> dict:
    name = str(data.get("name", "")).strip()
    if not name:
        raise ValueError("Name is required")
    sid = db.insert("student", {
        "name": name[:80], "grade": str(data.get("grade", "")).strip()[:40], "subject": "Math",
        "level": _level(data.get("level")), "next_sheet": _int(data.get("next_sheet"), 1),
        "notes": str(data.get("notes", ""))[:2000], "active": 1, "created_at": time.time(),
    })
    return get(sid)


def update(student_id: int, data: dict) -> dict | None:
    allowed = {}
    for k in ("name", "grade", "level", "next_sheet", "notes", "active"):
        if k in data:
            v = data[k]
            if k == "level":
                v = _level(v)
            elif k == "next_sheet":
                v = _int(v, 1)
            elif k == "active":
                v = 1 if v in (1, True, "1", "true") else 0
            else:
                v = str(v)
            allowed[k] = v
    if "name" in allowed:
        allowed["name"] = allowed["name"].strip()[:80]
        if not allowed["name"]:
            raise ValueError("Name is required")
    if not db.one("SELECT id FROM student WHERE id=?", (student_id,)):
        raise ValueError("Student not found")
    db.update("student", student_id, allowed)
    return get(student_id)


def delete(student_id: int) -> None:
    from . import submissions
    for s in db.q("SELECT id FROM submission WHERE student_id=?", (student_id,)):
        submissions.delete(s["id"])
    db.run("DELETE FROM student WHERE id=?", (student_id,))
