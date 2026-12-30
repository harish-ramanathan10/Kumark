"""Kumon Reading: its levels, Reading student profiles, and stacks with Math and Reading mixed."""
import random

import pytest

from station import ai, levels, overview, samples, sorting
from test_api import http  # noqa: F401  (fixture)
from test_stacks import review_all, signin, upload, wait


def test_reading_levels():
    assert levels.READING[:7] == ["7A", "6A", "5A", "4A", "3A", "2A", "AI"] and levels.READING[-3:] == ["J", "K", "L"]
    assert len(levels.READING) == 27
    # each subject carries on into its own next level
    assert levels.next_position("R-2A", 200) == ("R-AI", 1) and levels.next_position("2A", 200) == ("A", 1)
    assert levels.next_position("R-III", 200) == ("R-J", 1) and levels.next_position("I", 200) == ("J", 1)
    assert levels.next_position("CII", 200, "reading") == ("DI", 1)
    assert levels.follows(("R-BII", 200), ("R-CI", 1)) and not levels.follows(("R-BII", 200), ("C", 1))
    # J is a different place in each subject
    assert levels.linear("R-J", 1) - levels.linear("R-III", 200) == 1 and levels.level_rank("J") != levels.level_rank("R-J")
    assert levels.label("R-CII", 5, 9) == "CII 5\u20139"


@pytest.mark.parametrize("raw,want", [("A1", "AI"), ("a-ii", "AII"), ("Al", "AI"), ("B 2", "BII"), ("I2", "III"), ("II", "II"),
                                      ("GII", "GII"), ("J", "J"), ("2A", "2A"), ("C", "C"), ("Q", ""), ("A3", "")])
def test_levels_are_read_however_written(raw, want):
    assert levels.normalize(raw) == want


def test_a_page_knows_its_subject():
    assert ai.clean_page({"level": "AI", "subject": "math"})["subject"] == "reading"  # only Reading has AI
    assert ai.clean_page({"level": "C", "subject": "reading"})["subject"] == "math"
    assert ai.clean_page({"level": "J", "subject": "reading"})["subject"] == "reading"  # both have J: what was read decides
    assert ai.clean_page({"level": "3A"})["subject"] == "math"
    assert "reading" in ai.SCHEMA_PAGE["properties"]["subject"]["enum"] and "Reading" in ai.GRADE_PROMPT


def test_reading_pages_are_generated_for_every_level():
    for lv in levels.READING:
        img, t = samples.render_page(lv, 51, "a", random.Random(1), "Zoe Lim", subject="reading")
        assert t["subject"] == "reading" and t["level"] == lv and len(t["questions"]) >= 4
        assert all(q["correct_answer"] for q in t["questions"])


def test_reading_profiles(http):
    signin(http)
    m = http("/api/students", {"name": "Maya Patel", "level": "C", "next_sheet": 131})
    r = http("/api/students", {"name": "Maya Patel", "subject": "reading", "level": "a2"})
    assert (m["subject"], r["subject"], r["level"]) == ("math", "reading", "AII")
    assert r["clashes"] == []  # the same child in another subject is not a clash
    assert "Reading level" in http("/api/students", {"name": "Leo", "subject": "reading", "level": "C"}, expect=400)["error"]
    assert "Math level" in http("/api/students", {"name": "Leo", "level": "AI"}, expect=400)["error"]
    # moving a profile to Reading keeps a level both have, and forgets where in it they were
    x = http(f"/api/students/{m['id']}", {"subject": "reading", "level": "2A"})
    assert (x["subject"], x["level"], x["sheet_known"]) == ("reading", "2A", 0)


PILES = [
    {"name": "Maya Patel", "subject": "math", "write": "Maya P.", "level": "C", "first": 131, "count": 2},
    {"name": "Maya Patel", "subject": "reading", "write": "Maya P.", "level": "AI", "first": 51, "count": 3},
    {"name": "Arjun Singh", "subject": "math", "write": "Arjun S.", "level": "B", "first": 91, "count": 2},
    {"name": "Zoe Lim", "subject": "reading", "write": "", "level": "J", "first": 21, "count": 2},
]


def test_a_mixed_math_and_reading_stack(http):
    """One child in both subjects, a Reading pile with no name, and a Reading J next to Math levels."""
    signin(http)
    ids = {}
    for name, subj, level, nxt in (("Maya Patel", "math", "C", 131), ("Maya Patel", "reading", "AI", 51),
                                   ("Arjun Singh", "math", "B", 91), ("Zoe Lim", "reading", "J", 21)):
        ids[(name, subj)] = http("/api/students", {"name": name, "subject": subj, "level": level, "next_sheet": nxt, "workload": "10"})["id"]
    http("/api/settings", {"scanner_mode": "both_sides"})
    sid = upload(http, samples.stack_pdfs(PILES, "both_sides", seed=5))
    http(f"/api/stacks/{sid}/start", {})
    s = wait(http, sid)
    assert s["status"] == "review", s["items"]
    got = [(p["student_id"], p["level"], p["first_sheet"], p["sheet_count"]) for p in s["packages"]]
    assert got == [(ids[("Maya Patel", "math")], "C", 131, 2), (ids[("Maya Patel", "reading")], "AI", 51, 3),
                   (ids[("Arjun Singh", "math")], "B", 91, 2), (ids[("Zoe Lim", "reading")], "J", 21, 2)]
    assert [p["student_subject"] for p in s["packages"]] == ["math", "reading", "math", "reading"]
    assert {r["subject"] for r in s["runs"]} == {"math", "reading"}
    assert [x["label"] for x in s["sheets"][:3]] == ["C 131", "C 132", "AI 51"]  # a sheet is front and back: no side letter
    # Reading pages are marked like Math ones, and the booklet summary is about the student
    w = http(f"/api/submissions/{s['packages'][1]['id']}")
    assert w["pages"][0]["sheet_label"] == "AI 51 a" and w["student_subject"] == "reading"
    assert all(q["correct_answer"] for p in w["pages"] for q in p["questions"])
    assert w["summary"].get("headline") and " you " not in " " + w["summary"]["overall_comment"].lower() + " "
    # a Reading pile can't be filed to a Math profile
    run = next(r for r in s["runs"] if r["subject"] == "reading")
    err = http(f"/api/stacks/{sid}/assign", {"run_id": run["id"], "student_id": ids[("Arjun Singh", "math")]}, expect=400)
    assert "Reading" in err["error"]
    # review, print, and each profile moves on in its own subject
    review_all(http, sid)
    r = http(f"/api/stacks/{sid}/print-marking", {"top": "first", "face": "down"})
    assert r["stack"]["status"] == "printed"
    rd = http(f"/api/students/{ids[('Maya Patel', 'reading')]}")
    ma = http(f"/api/students/{ids[('Maya Patel', 'math')]}")
    assert (rd["level"], rd["next_sheet"]) == ("AI", 54) and (ma["level"], ma["next_sheet"]) == ("C", 133)


def test_sorting_keeps_subjects_apart():
    def sheet(subject, level, n, name="", own=""):
        p = {"subject": subject, "level": level, "sheet_number": n, "side": "a", "written_name": name, "own_name": own,
             "sheet_confidence": 1, "upside_down": False, "blank": False, "fingerprint": ""}
        return (p, {**p, "side": "b", "written_name": ""})
    studs = [{"id": 1, "name": "Maya Patel", "short_name": "", "subject": "math", "level": "C", "next_sheet": 131},
             {"id": 2, "name": "Maya Patel", "short_name": "", "subject": "reading", "level": "C", "next_sheet": 131}]
    studs[1]["level"] = "CI"
    exp = {1: ("C", 131), 2: ("R-CI", 131)}
    faces = [sheet("math", "C", 131, "Maya P."), sheet("math", "C", 132), sheet("reading", "CI", 131, "Maya P."), sheet("reading", "CI", 132)]
    sheets = sorting.make_sheets(faces)
    runs = sorting.piles(sheets, studs, exp)
    res = sorting.match_runs(runs, sheets, studs, exp)
    assert [(r["start"], r["end"], x["student_id"], x["state"]) for r, x in zip(runs, res)] == [(0, 1, 1, "auto"), (2, 3, 2, "auto")]
    # Reading sheets with nobody in Reading are left for staff, not given to the Math profile
    res = sorting.match_runs(runs, sheets, studs[:1], {1: ("C", 131)})
    assert res[1]["student_id"] is None and "Reading" in res[1]["reason"]


def test_a_student_summary_with_actions(http):
    signin(http)
    sid = http("/api/students", {"name": "Maya Patel", "level": "C", "next_sheet": 131, "workload": "10"})["id"]
    assert http(f"/api/students/{sid}")["summary"] is None  # nothing marked yet
    http("/api/settings", {"scanner_mode": "both_sides"})
    k = upload(http, samples.stack_pdfs([{"name": "Maya Patel", "write": "Maya P.", "level": "C", "first": 131, "count": 3}], "both_sides", seed=9))
    http(f"/api/stacks/{k}/start", {})
    wait(http, k)
    st = http(f"/api/students/{sid}")
    m = st["summary"]
    assert m and m["headline"] and m["actions"] and st["summary_pending"] is False  # demo mode: from the marks, no AI
    assert all(i["tone"] in ("good", "watch") and i["title"] for i in m["insights"])
    text = " ".join([m["headline"], m["overview"], *m["actions"], *(i["title"] + " " + i["detail"] for i in m["insights"])]).lower()
    assert " you " not in f" {text} " and "maya" in text


def test_summary_rules_point_at_what_to_do():
    f = {"first": "Leo", "subject": "reading", "level": "BI", "workbooks": 10, "average": 74.0, "recent_average": 66.0, "earlier_average": 82.0,
         "perfect_recent": 0, "recent_count": 5, "minutes_recent": 14.0, "minutes_earlier": 9.0,
         "weak_skills": [{"skill": "Punctuation", "pct": 55.0, "questions": 20}], "strong_skills": [], "repeated": ["Punctuation"],
         "blanks_recent": 4, "booklets": []}
    m = overview.rule_summary(f)
    titles = " ".join(i["title"] for i in m["insights"])
    assert "dropped" in titles and "Punctuation" in titles and "Slower" in titles
    assert any("repeat" in a.lower() for a in m["actions"]) and any("punctuation" in a.lower() for a in m["actions"])
    assert "Reading level BI" in m["overview"]


def test_a_generated_test_stack_with_both_subjects(http):
    """Settings' test stacks use the whole roster: Reading profiles get Reading pages, and every page ends up with a profile of its own subject."""
    signin(http)
    roster = []
    for name, subj, level, nxt in (("Maya Patel", "math", "C", 131), ("Maya Patel", "reading", "BII", 61), ("Zoe Lim", "reading", "EI", 11),
                                   ("Arjun Singh", "math", "B", 91), ("Leo Brown", "reading", "4A", 101)):
        roster.append(http("/api/students", {"name": name, "subject": subj, "level": level, "next_sheet": nxt, "workload": "10"}))
    http("/api/settings", {"scanner_mode": "both_sides"})
    opts = {**samples.SCRAMBLE["messy"], "count": 5, "sheets_min": 2, "sheets_max": 4, "seed": 21}
    files, notes = samples.test_stack(roster, opts, "both_sides")
    assert {s["subject"] for s in notes["students"]} == {"math", "reading"}
    sid = http("/api/stacks", {})["id"]
    for part, p, pdf in files:
        http(f"/api/stacks/{sid}/files?part={part}&pass={p}&filename=t.pdf", raw=pdf, ctype="application/pdf")
    http(f"/api/stacks/{sid}/start", {})
    s = wait(http, sid)
    subj = {r["id"]: r["subject"] for r in roster}
    name = {r["id"]: r["name"] for r in roster}
    filed = 0
    for p in s["packages"]:
        w = http(f"/api/submissions/{p['id']}")
        want = subj[p["student_id"]]
        assert all((pg["sheet_label"] or "").split(" ")[0] in (levels.READING if want == "reading" else levels.MATH)
                   for pg in w["pages"] if pg["sheet_label"]), (name[p["student_id"]], want, [pg["sheet_label"] for pg in w["pages"]])
        filed += 1
    assert filed >= 3


def test_gemini_writes_the_summary_once_per_change(http, monkeypatch):
    import time as _t
    from station import config
    signin(http)
    sid = http("/api/students", {"name": "Maya Patel", "level": "C", "next_sheet": 131, "workload": "10"})["id"]
    http("/api/settings", {"scanner_mode": "both_sides"})
    k = upload(http, samples.stack_pdfs([{"name": "Maya Patel", "write": "Maya P.", "level": "C", "first": 131, "count": 2}], "both_sides", seed=4))
    http(f"/api/stacks/{k}/start", {})
    wait(http, k)
    calls = []
    monkeypatch.setattr(ai, "summarize_student", lambda f, draft: (calls.append(f["first"]), {
        "headline": "Maya is doing well.", "overview": "Maya is accurate.", "insights": [], "actions": ["Keep Maya on the current plan."]})[1])
    monkeypatch.setattr(type(config.get_settings()), "gemini_api_key", property(lambda self: "test-key"))
    monkeypatch.setattr(config.get_settings(), "ai_provider", "gemini")
    first, pending = overview.summary(sid)
    assert pending and first["source"] == "marks"  # from the marks while Gemini writes
    for _ in range(50):
        if not overview._RUNNING:
            break
        _t.sleep(0.05)
    again, pending = overview.summary(sid)
    assert not pending and again["source"] == "ai" and again["headline"] == "Maya is doing well."
    overview.summary(sid)
    assert calls == ["Maya"]  # written once until the workbooks change
