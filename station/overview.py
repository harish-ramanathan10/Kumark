"""A student's overall summary, for the instructor: how they are doing across
all their workbooks, and what to do next.

Insights come from the marks themselves (accuracy and its trend, speed, the
skills losing marks, repeated mistakes, blank answers), so they are always
there and cost nothing. With a Gemini key, Gemini writes the overview from
those facts and the recent booklet summaries; it is cached per student and
written again only when their workbooks change.
"""
from __future__ import annotations

import hashlib
import json
import threading

from . import ai, config, db, levels

_RUNNING: set[int] = set()
_LOCK = threading.Lock()
DONE = ("graded", "needs_review", "approved")


def _pct(score, total):
    return round(100 * score / total, 1) if total else None


def _avg(vals):
    vals = [v for v in vals if v is not None]
    return round(sum(vals) / len(vals), 1) if vals else None


def facts(student_id: int) -> dict:
    """The numbers the summary is built from."""
    st = db.one("SELECT id, name, subject, level FROM student WHERE id=?", (student_id,))
    subs = db.q(f"""SELECT id, level, first_sheet, sheet_count, score, max_score, minutes, summary, status, created_at
                    FROM submission WHERE student_id=? AND status IN ({','.join('?' * len(DONE))}) AND max_score>0
                    ORDER BY created_at, id""", (student_id, *DONE))
    pcts = [_pct(s["score"], s["max_score"]) for s in subs]
    per_sheet = [round(s["minutes"] / (s["sheet_count"] or 1), 1) if s["minutes"] else None for s in subs]
    recent, before = pcts[-5:], pcts[-10:-5]
    ids = [s["id"] for s in subs[-10:]]
    skills, repeated, blanks = [], [], 0
    if ids:
        marks = ",".join("?" * len(ids))
        skills = db.q(f"""SELECT COALESCE(NULLIF(skill,''),'Other') skill, COUNT(*) n, SUM(mark) marks,
                                 COUNT(DISTINCT CASE WHEN mark<1 THEN submission_id END) books
                          FROM question WHERE submission_id IN ({marks}) GROUP BY 1""", ids)
        for k in skills:
            k["pct"] = _pct(k["marks"], k["n"])
        repeated = [k["skill"] for k in skills if k["books"] >= 2 and k["pct"] is not None and k["pct"] < 85]
        last5 = ids[-5:]
        blanks = db.one(f"""SELECT COUNT(*) n FROM question WHERE submission_id IN ({','.join('?' * len(last5))})
                            AND TRIM(COALESCE(student_answer,''))='' AND mark=0""", last5)["n"]
    weak = sorted([k for k in skills if k["n"] >= 3 and k["pct"] is not None and k["pct"] < 90], key=lambda k: (k["pct"], -k["n"]))[:3]
    strong = sorted([k for k in skills if k["n"] >= 4 and k["pct"] is not None and k["pct"] >= 95], key=lambda k: -k["n"])[:2]
    booklets = []
    for s in subs[-4:]:
        try:
            sm = json.loads(s["summary"] or "{}")
        except (TypeError, ValueError):
            sm = {}
        if sm.get("headline"):
            booklets.append({"sheets": f"{s['level'] or ''} {s['first_sheet'] or ''}".strip(), "score": _pct(s["score"], s["max_score"]),
                             "headline": sm.get("headline"), "focus_areas": sm.get("focus_areas") or []})
    return {
        "name": (st or {}).get("name") or "", "first": ((st or {}).get("name") or "The student").split(" ")[0],
        "subject": levels.subject_name((st or {}).get("subject")), "level": (st or {}).get("level") or "",
        "workbooks": len(subs), "average": _avg(pcts), "recent_average": _avg(recent), "earlier_average": _avg(before),
        "perfect_recent": sum(1 for p in recent if p == 100), "recent_count": len(recent),
        "minutes_recent": _avg(per_sheet[-5:]), "minutes_earlier": _avg(per_sheet[-10:-5]),
        "weak_skills": [{"skill": k["skill"], "pct": k["pct"], "questions": k["n"]} for k in weak],
        "strong_skills": [k["skill"] for k in strong], "repeated": repeated[:3], "blanks_recent": blanks,
        "booklets": booklets, "key": hashlib.sha1(json.dumps([[s["id"], s["status"], s["score"]] for s in subs]).encode()).hexdigest()[:16],
    }


def rule_summary(f: dict) -> dict:
    """The summary straight from the numbers: always available, no AI needed."""
    who = f["first"]
    ins, acts = [], []
    ra, ea, n = f["recent_average"], f["earlier_average"], f["recent_count"]
    if ra is not None:
        if ra >= 90:
            ins.append({"tone": "good", "title": f"Accurate: {round(ra)}% over the last {n} workbook{'s' if n != 1 else ''}",
                        "detail": f"{f['perfect_recent']} of them fully correct." if f["perfect_recent"] else "Only small slips."})
        elif ra < 70:
            ins.append({"tone": "watch", "title": f"Struggling: {round(ra)}% over the last {n} workbook{'s' if n != 1 else ''}",
                        "detail": "Marks are low enough that the work may be too hard right now."})
            acts.append(f"Have {who} repeat the last set before moving on.")
        if ea is not None and ra - ea >= 8:
            ins.append({"tone": "good", "title": f"Improving: {round(ea)}% to {round(ra)}%", "detail": "Accuracy is up on the workbooks before."})
        elif ea is not None and ea - ra >= 8:
            ins.append({"tone": "watch", "title": f"Accuracy dropped: {round(ea)}% to {round(ra)}%",
                        "detail": "Often a sign the new material needs going over."})
            acts.append(f"Go over the newest material with {who} before the next set.")
    for k in f["weak_skills"][:2]:
        rep = k["skill"] in f["repeated"]
        ins.append({"tone": "watch", "title": f"{k['skill']}: {round(k['pct'])}% correct",
                    "detail": f"{k['questions']} questions" + (", wrong in more than one workbook." if rep else ".")})
    if f["weak_skills"]:
        acts.append(f"Review {f['weak_skills'][0]['skill'].lower()} with {who}" + (" using the marked examples." if f["weak_skills"][0]["skill"] in f["repeated"] else "."))
    mr, me = f["minutes_recent"], f["minutes_earlier"]
    if mr and me and mr >= me * 1.3 and mr - me >= 2:
        ins.append({"tone": "watch", "title": f"Slower: {me:g} to {mr:g} minutes a sheet", "detail": "Check whether the work got harder or focus slipped."})
        acts.append(f"Time {who}'s next set and watch where they slow down.")
    elif mr and me and mr <= me * 0.8 and (ra or 0) >= 85:
        ins.append({"tone": "good", "title": f"Faster: {me:g} to {mr:g} minutes a sheet", "detail": "Speed is up without losing accuracy."})
    if f["blanks_recent"] >= 3:
        ins.append({"tone": "watch", "title": f"{f['blanks_recent']} questions left blank recently", "detail": "Skipped rather than answered wrongly."})
        acts.append(f"Ask {who} to attempt every question, even when unsure.")
    if f["strong_skills"] and len(ins) < 4:
        ins.append({"tone": "good", "title": f"Strong in {f['strong_skills'][0].lower()}", "detail": "Rarely loses marks here."})
    if ra is not None and ra >= 92 and not f["weak_skills"]:
        acts.append(f"{who} could take on a larger workload or move ahead.")
    if not acts and ra is not None:
        acts.append(f"Keep {who} on the current plan.")
    if ra is None:
        headline = "No marked workbooks yet."
    elif ra >= 90:
        headline = "Doing very well."
    elif ra >= 80:
        headline = "On track, with a few skills to tidy up."
    elif ra >= 70:
        headline = "Getting there; a couple of skills need work."
    else:
        headline = "Needs support at this level."
    lines = []
    if ra is not None:
        lines.append(f"{who} has {f['workbooks']} marked workbook{'s' if f['workbooks'] != 1 else ''}"
                     + (f" in {'Reading' if f['subject'] == 'reading' else 'Math'} level {f['level']}" if f["level"] else "")
                     + f", averaging {round(f['average'])}% overall and {round(ra)}% recently.")
        if f["weak_skills"]:
            lines.append(f"Most lost marks are in {' and '.join(k['skill'].lower() for k in f['weak_skills'][:2])}.")
    return {"headline": headline, "overview": " ".join(lines), "insights": ins[:4], "actions": acts[:3], "source": "marks"}


def summary(student_id: int) -> tuple[dict | None, bool]:
    """(summary, still_writing). Gemini's summary when it is up to date; otherwise the
    one from the marks, while Gemini writes a new one in the background."""
    f = facts(student_id)
    if not f["workbooks"]:
        return None, False
    row = db.one("SELECT summary, summary_key FROM student WHERE id=?", (student_id,)) or {}
    cached = None
    try:
        cached = json.loads(row.get("summary") or "null")
    except (TypeError, ValueError):
        cached = None
    if cached and row.get("summary_key") == f["key"]:
        return cached, False
    base = rule_summary(f)
    if config.get_settings().ai_provider == "demo" or not config.get_settings().gemini_api_key:
        return base, False
    with _LOCK:
        busy = student_id in _RUNNING
        if not busy:
            _RUNNING.add(student_id)
    if not busy:
        threading.Thread(target=_write, args=(student_id, f, base), daemon=True).start()
    return base, True


def _write(student_id: int, f: dict, base: dict) -> None:
    try:
        out = ai.summarize_student(f, base)
        out["source"] = "ai"
    except Exception:  # noqa: BLE001  the summary from the marks stands
        out = base
    try:
        db.update("student", student_id, {"summary": json.dumps(out), "summary_key": f["key"]})
    finally:
        with _LOCK:
            _RUNNING.discard(student_id)
