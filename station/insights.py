"""Numbers for the Overview and Insights screens."""
from __future__ import annotations

import time

from . import config, db

DONE = "('graded','needs_review','approved')"


def _since_midnight(now: float) -> float:
    t = time.localtime(now)
    return t.tm_hour * 3600 + t.tm_min * 60 + t.tm_sec


def submissions_order():
    from . import submissions
    return submissions.review_order()


def overview() -> dict:
    s = config.get_settings()
    now = time.time()
    week = now - 7 * 86400
    subs = db.q(f"SELECT * FROM submission WHERE status IN {DONE}")
    graded_week = [x for x in subs if (x["graded_at"] or x["created_at"]) > week]
    pcts = [100 * x["score"] / x["max_score"] for x in subs if x["max_score"]]
    approved = [x for x in subs if x["status"] == "approved"]
    agree = db.one("""SELECT COUNT(*) n, SUM(CASE WHEN q.mark=q.ai_mark THEN 1 ELSE 0 END) same
                      FROM question q JOIN submission s ON s.id=q.submission_id WHERE s.status='approved'""")
    pages_appr = sum(x["page_count"] or 0 for x in approved)
    tutor_min = sum((x["tutor_seconds"] or 0) for x in approved) / 60
    manual_min = pages_appr * s.manual_minutes_per_page
    saved = (manual_min - tutor_min) if approved else None

    weeks = []
    for i in range(7, -1, -1):
        a, b = now - (i + 1) * 7 * 86400, now - i * 7 * 86400
        ws = [x for x in subs if a < (x["graded_at"] or x["created_at"]) <= b]
        wp = [100 * x["score"] / x["max_score"] for x in ws if x["max_score"]]
        weeks.append({"start": a, "count": len(ws), "pages": sum(x["page_count"] or 0 for x in ws),
                      "avg": round(sum(wp) / len(wp), 1) if wp else None})
    buckets = [("<50", 0, 50), ("50-69", 50, 70), ("70-79", 70, 80), ("80-89", 80, 90), ("90-100", 90, 101)]
    dist = [{"label": l, "count": sum(1 for p in pcts if lo <= p < hi)} for l, lo, hi in buckets]
    by_level = db.q(f"""SELECT level, COUNT(*) n, ROUND(AVG(100.0*score/max_score),1) avg,
                               ROUND(AVG(CASE WHEN minutes IS NOT NULL THEN minutes*1.0/COALESCE(sheet_count,1) END),1) min_per_sheet
                        FROM submission WHERE status IN {DONE} AND max_score>0 AND level!='' GROUP BY level ORDER BY level""")
    skills = db.q(f"""SELECT COALESCE(NULLIF(q.skill,''),'Other') skill, COUNT(*) n, SUM(1-q.mark) lost
                      FROM question q JOIN submission s ON s.id=q.submission_id WHERE s.status IN {DONE}
                      GROUP BY 1 HAVING lost>0 ORDER BY lost DESC LIMIT 6""")
    attention = []
    for st in db.q("SELECT id, name, level FROM student WHERE active=1"):
        last = db.q(f"""SELECT score, max_score FROM submission WHERE student_id=? AND status IN {DONE} AND max_score>0
                        ORDER BY id DESC LIMIT 3""", (st["id"],))
        if not last:
            continue
        avg = sum(100 * x["score"] / x["max_score"] for x in last) / len(last)
        if avg < 75:
            attention.append({**st, "avg": round(avg, 1), "n": len(last)})
    attention.sort(key=lambda r: r["avg"])
    per_sheet = [x["minutes"] / (x["sheet_count"] or 1) for x in subs if x["minutes"]]
    return {
        "min_per_sheet": round(sum(per_sheet) / len(per_sheet), 1) if per_sheet else None,
        "worksheets": len(subs),
        "worksheets_week": len(graded_week),
        "pages": sum(x["page_count"] or 0 for x in subs),
        "avg_score": round(sum(pcts) / len(pcts), 1) if pcts else None,
        "approved": len(approved),
        "agreement": round(100 * agree["same"] / agree["n"], 1) if agree["n"] else None,
        "questions_checked": agree["n"],
        "minutes_saved": round(saved, 1) if saved is not None else None,
        "time_saved_pct": round(100 * saved / manual_min, 1) if approved and manual_min else None,
        "tutor_min_per_page": round(tutor_min / pages_appr, 2) if pages_appr else None,
        "manual_minutes_per_page": s.manual_minutes_per_page,
        "pending_review": db.one(f"""SELECT COUNT(*) n FROM question q JOIN submission s ON s.id=q.submission_id
                                     WHERE q.needs_review=1 AND q.reviewed_at IS NULL AND s.status IN ('needs_review','graded')""")["n"],
        "to_review": len(submissions_order()),
        # stacks waiting for someone: piles to sort out, packages to check, or passes to rescan
        "stacks_to_review": db.one("SELECT COUNT(*) n FROM stack WHERE status IN ('sort','review','blocked','ready')")["n"]
        + db.one("SELECT COUNT(*) n FROM submission WHERE stack_id IS NULL AND status IN ('needs_review','graded')")["n"],
        "marked_today": sum(1 for x in subs if (x["graded_at"] or x["created_at"]) > now - _since_midnight(now)),
        "in_progress": db.one("SELECT COUNT(*) n FROM submission WHERE status IN ('queued','grading')")["n"],
        "students": db.one("SELECT COUNT(*) n FROM student WHERE active=1")["n"],
        "weeks": weeks,
        "distribution": dist,
        "by_level": by_level,
        "skills": skills,
        "attention": attention[:6],
    }
