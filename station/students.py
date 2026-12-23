"""Student records (first name + last initial only, by design)."""
from __future__ import annotations

import time

from . import db


def list_all(include_inactive: bool = False) -> list[dict]:
    rows = db.q("SELECT * FROM student" + ("" if include_inactive else " WHERE active=1") + " ORDER BY display_name")
    for r in rows:
        r["recent_scores"] = [
            x["score"] for x in db.q(
                """SELECT p.score FROM page p JOIN batch b ON b.id=p.batch_id
                   WHERE b.student_id=? AND p.score IS NOT NULL ORDER BY p.id DESC LIMIT 7""",
                (r["id"],),
            )
        ][::-1]
    return rows


def get(student_id: int) -> dict | None:
    s = db.one("SELECT * FROM student WHERE id=?", (student_id,))
    if not s:
        return None
    s["sheets"] = db.q(
        """SELECT p.id page_id, p.sheet_id, p.side, p.score, b.id batch_id, b.finished_at
           FROM page p JOIN batch b ON b.id=p.batch_id
           WHERE b.student_id=? AND p.score IS NOT NULL ORDER BY p.id DESC LIMIT 40""",
        (student_id,),
    )
    s["often_wrong"] = db.q(
        """SELECT p.sheet_id, a.question_no, a.read_text, a.key_text FROM answer a
           JOIN page p ON p.id=a.page_id JOIN batch b ON b.id=p.batch_id
           WHERE b.student_id=? AND a.verdict='wrong' ORDER BY a.id DESC LIMIT 12""",
        (student_id,),
    )
    return s


def create(display_name: str, level: str, next_sheet: int, grade: str = "", subject: str = "Math") -> dict:
    name = display_name.strip()
    if not name:
        raise ValueError("Name is required")
    sid = db.insert("student", {"display_name": name, "grade": grade.strip(), "subject": subject, "level": level.strip().upper(),
                                "next_sheet": int(next_sheet), "active": 1, "created_at": time.time()})
    return get(sid)


def update(student_id: int, changes: dict) -> dict | None:
    allowed = {k: v for k, v in changes.items() if k in ("display_name", "grade", "subject", "level", "next_sheet", "active")}
    if "level" in allowed:
        allowed["level"] = str(allowed["level"]).upper()
    db.update("student", student_id, allowed)
    return get(student_id)
