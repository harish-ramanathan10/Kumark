"""Sorting a stack: every mix-up from the plan, workloads, print mapping, and a
random-shuffle check that no page is ever filed under the wrong student."""
import random
from types import SimpleNamespace

import pytest
from station import corrections, sorting, workloads
from station.levels import next_position

_id = [0]


def page(level="", n=None, side="a", name="", own="", blank=False, upside=False, conf=0.97):
    _id[0] += 1
    return {"id": _id[0], "level": level, "sheet_number": n, "side": side, "written_name": name, "own_name": own,
            "blank": blank, "upside_down": upside, "sheet_confidence": conf, "fingerprint": ""}


def sheet(level, n, name="", own="", turned=False, upside=False):
    a, b = page(level, n, "a", name, own, upside=upside), page(level, n, "b", "", own, upside=upside)
    return (b, a) if turned else (a, b)


def blank():
    return (page(blank=True, side=""), page(blank=True, side=""))


STUDENTS = [
    {"id": 1, "name": "Maya Patel", "short_name": "", "level": "C", "next_sheet": 131},
    {"id": 2, "name": "Arjun Singh", "short_name": "", "level": "B", "next_sheet": 91},
    {"id": 3, "name": "Chloe Nguyen", "short_name": "", "level": "C", "next_sheet": 66},
    {"id": 4, "name": "Liam Brown", "short_name": "", "level": "A", "next_sheet": 152},
]


def expected(students):
    return {s["id"]: (s["level"], s["next_sheet"]) if s["level"] else None for s in students}


def sort(faces, students=STUDENTS):
    sheets = sorting.make_sheets(faces)
    runs = sorting.piles(sheets, students, expected(students))
    res = sorting.match_runs(runs, sheets, students, expected(students))
    return sheets, runs, res


def owners(sheets, runs, res):
    """Student id per worksheet sheet position (None = left for staff)."""
    out = {}
    for r, x in zip(runs, res):
        for s in sorting.run_sheets(r, sheets):
            out[s["idx"]] = x["student_id"] if x["state"] in ("auto", "confirmed") else None
    return out


def test_three_named_piles_are_filed():
    faces = [sheet("C", 131, "Maya P."), sheet("C", 132), sheet("C", 133),
             sheet("B", 91, "Arjun S."), sheet("B", 92),
             sheet("C", 66, "Chloe N."), sheet("C", 67)]
    sheets, runs, res = sort(faces)
    assert [(r["start"], r["end"]) for r in runs] == [(0, 2), (3, 4), (5, 6)]
    assert [x["student_id"] for x in res] == [1, 2, 3] and all(x["state"] == "auto" for x in res)


def test_name_written_on_the_second_sheet():
    sheets, runs, res = sort([sheet("C", 131), sheet("C", 132, "Maya P."), sheet("C", 133)])
    assert owners(sheets, runs, res) == {0: 1, 1: 1, 2: 1}
    # but not when the sheet before says it's someone else's, or another student starts there
    sheets, runs, res = sort([sheet("C", 130, own="Chloe Nguyen"), sheet("C", 131, "Maya P.")])
    assert owners(sheets, runs, res)[0] == 3 and "numbers_differ" in res[0]["tags"]  # her name wins, flagged


def test_shuffled_pile_is_kept_together():
    sheets, runs, res = sort([sheet("C", 131, "Maya P."), sheet("C", 133), sheet("C", 132), sheet("B", 91, "Arjun S.")])
    assert [(r["start"], r["end"]) for r in runs] == [(0, 2), (3, 3)]
    assert "reordered" in runs[0]["tags"] and res[0]["student_id"] == 1
    assert [s["ident"][1] for s in sorting.sheet_order(sorting.run_sheets(runs[0], sheets))] == [131, 132, 133]


def test_missing_sheet_stays_with_the_pile():
    sheets, runs, res = sort([sheet("C", 131, "Maya P."), sheet("C", 132), sheet("C", 134)])
    o = owners(sheets, runs, res)
    assert o == {0: 1, 1: 1, 2: 1} and "gap" in res[1]["tags"]


def test_gap_is_not_bridged_when_another_student_starts_there():
    st = STUDENTS + [{"id": 5, "name": "Noah Kim", "short_name": "", "level": "C", "next_sheet": 134}]
    sheets, runs, res = sort([sheet("C", 131, "Maya P."), sheet("C", 132), sheet("C", 134)], st)
    assert owners(sheets, runs, res)[2] is None  # left for staff, never guessed


def test_unnamed_pile_carrying_on_from_a_named_one_goes_to_staff():
    st = STUDENTS + [{"id": 9, "name": "Mia Khan", "short_name": "", "level": "C", "next_sheet": 133}]
    sheets, runs, res = sort([sheet("C", 131, "Maya P."), sheet("C", 132), sheet("C", 133), sheet("C", 134)], st)
    o = owners(sheets, runs, res)
    assert o[0] == o[1] == 1 and o[2] is None and o[3] is None
    sheets, runs, res = sort([sheet("C", 131, "Maya P.", own="Maya Patel"), sheet("C", 132), sheet("C", 133, own="Maya Patel")], st)
    assert owners(sheets, runs, res) == {0: 1, 1: 1, 2: 1}  # her own name on the sheet keeps it whole


def test_unnamed_pile_filed_only_when_one_student_fits():
    sheets, runs, res = sort([sheet("B", 91), sheet("B", 92)])
    assert res[0]["student_id"] == 2 and "no_name" in res[0]["tags"]
    twins = STUDENTS + [{"id": 6, "name": "Ava Singh", "short_name": "", "level": "B", "next_sheet": 91}]
    sheets, runs, res = sort([sheet("B", 91), sheet("B", 92)], twins)
    assert res[0]["state"] == "unsure" and set(res[0]["suggestions"]) == {2, 6}


def test_two_students_with_the_same_short_name():
    st = STUDENTS + [{"id": 7, "name": "Maya Peters", "short_name": "", "level": "E", "next_sheet": 12}]
    sheets, runs, res = sort([sheet("C", 131, "Maya P."), sheet("C", 132)], st)
    assert res[0]["student_id"] == 1 and "same_name" in res[0]["tags"]  # the sheet numbers decide
    st2 = STUDENTS + [{"id": 7, "name": "Maya Peters", "short_name": "", "level": "C", "next_sheet": 131}]
    sheets, runs, res = sort([sheet("C", 131, "Maya P."), sheet("C", 132)], st2)
    assert res[0]["state"] == "unsure" and set(res[0]["suggestions"]) >= {1, 7}


def test_a_clear_name_wins_even_when_the_numbers_disagree():
    sheets, runs, res = sort([sheet("F", 12, "Maya P."), sheet("F", 13)])
    assert res[0]["student_id"] == 1 and "numbers_differ" in res[0]["tags"]
    # but not when the name is only half right and another student fits the numbers
    st = STUDENTS + [{"id": 9, "name": "Maya Ross", "short_name": "", "level": "F", "next_sheet": 12}]
    sheets, runs, res = sort([sheet("C", 131, "Maya R."), sheet("C", 132)], st)
    assert res[0]["state"] == "unsure" or res[0]["student_id"] == 1


@pytest.mark.parametrize("written", ["Maya P.", "Maya Patel", "maya patel", "Maya", "Patel, Maya", "Patel Maya", "Patel", "Mya P.", "MAYA P", "M. Patel", "Patel M."])
def test_any_way_of_writing_the_name(written):
    sheets, runs, res = sort([sheet("C", 131, written), sheet("C", 132)])
    assert res[0]["student_id"] == 1, (written, res[0])


def test_short_forms_and_accents():
    st = [{"id": 1, "name": "Christopher Lee", "short_name": "", "level": "D", "next_sheet": 20},
          {"id": 2, "name": "Zoë O'Brien", "short_name": "", "level": "B", "next_sheet": 5},
          {"id": 3, "name": "Arjun Singh", "short_name": "", "level": "E", "next_sheet": 80}]
    for written, want in (("Chris L.", 1), ("Chris", 1), ("Zoe O.", 2), ("Arjn S", 3), ("arjun", 3)):
        sheets, runs, res = sort([sheet("A", 1, written)], st)
        assert res[0]["student_id"] == want, (written, res[0])


def test_first_name_only_with_two_students_of_that_name():
    st = STUDENTS + [{"id": 7, "name": "Maya Kim", "short_name": "", "level": "E", "next_sheet": 40}]
    sheets, runs, res = sort([sheet("E", 40, "Maya"), sheet("E", 41)], st)
    assert res[0]["student_id"] == 7 and "same_name" in res[0]["tags"]  # the sheet numbers decide
    sheets, runs, res = sort([sheet("B", 5, "Maya")], st)
    assert res[0]["state"] == "unsure"  # neither fits: staff decide


def test_unknown_name_offers_a_new_student():
    sheets, runs, res = sort([sheet("D", 5, "Zara Q."), sheet("D", 6)])
    assert res[0]["state"] == "unknown" and res[0]["new_name"] == "Zara Q."


def test_messy_handwriting_still_matches():
    assert sorting.name_score("Maya R.", STUDENTS[0]) < 0.85 < sorting.name_score("maya p", STUDENTS[0])
    assert sorting.name_score("Mya P.", STUDENTS[0]) >= 0.6
    sheets, runs, res = sort([sheet("C", 131, "Mya P."), sheet("C", 132)])
    assert res[0]["state"] in ("auto", "unsure") and (res[0]["student_id"] == 1 or 1 in res[0]["suggestions"])


def test_level_change_is_continuous_and_repeats_are_tagged():
    st = [{"id": 1, "name": "Maya Patel", "short_name": "", "level": "C", "next_sheet": 199}]
    sheets, runs, res = sort([sheet("C", 199, "Maya P."), sheet("C", 200), sheet("D", 1)], st)
    assert len(runs) == 1 and res[0]["student_id"] == 1
    st = [{"id": 1, "name": "Maya Patel", "short_name": "", "level": "C", "next_sheet": 141}]
    sheets, runs, res = sort([sheet("C", 131, "Maya P."), sheet("C", 132)], st)
    assert res[0]["student_id"] == 1 and "repeat" in res[0]["tags"]


def test_one_misread_number_is_put_right_but_a_stray_is_not():
    sheets = sorting.make_sheets([sheet("C", 131, "Maya P."), sheet("C", 138), sheet("C", 133)])
    assert sheets[1]["ident"] == ("C", 132) and "Read as C 138" in sheets[1]["corrected"]
    sheets = sorting.make_sheets([sheet("C", 131), sheet("G", 132), sheet("C", 133)])
    assert sheets[1]["ident"] == ("C", 132)
    sheets = sorting.make_sheets([sheet("C", 131), sheet("E", 50), sheet("C", 133)])
    assert sheets[1]["ident"] == ("E", 50) and not sheets[1]["corrected"]


def test_stray_sheet_from_another_pile():
    faces = [sheet("C", 131, "Maya P."), sheet("A", 152), sheet("C", 132), sheet("C", 133)]
    sheets, runs, res = sort(faces)
    o = owners(sheets, runs, res)
    assert o[1] == 4  # the stray goes to the student it follows on from
    assert o[0] == 1 and o.get(2) in (1, None) and o.get(3) in (1, None)  # never another student


def test_a_different_name_on_the_name_line_starts_a_new_pile():
    st = STUDENTS + [{"id": 8, "name": "Leo Park", "short_name": "", "level": "C", "next_sheet": 134}]
    faces = [sheet("C", 131, "Maya P.", own="Maya Patel"), sheet("C", 132, own="Maya Patel"), sheet("C", 133, own="Maya Patel"),
             sheet("C", 134, own="Leo Park"), sheet("C", 135, own="Leo Park")]
    sheets, runs, res = sort(faces, st)
    o = owners(sheets, runs, res)
    assert o == {0: 1, 1: 1, 2: 1, 3: 8, 4: 8}


def test_blank_pages_and_turned_or_upside_down_sheets():
    faces = [sheet("C", 131, "Maya P."), blank(), sheet("C", 132, turned=True), sheet("C", 133, upside=True)]
    sheets, runs, res = sort(faces)
    assert len(runs) == 1 and runs[0]["end"] == 3 and res[0]["student_id"] == 1
    assert sheets[2]["turned"] and sheets[2]["ident"] == ("C", 132) and sheets[3]["upside_down"]


def test_pairing_the_two_passes():
    up = [page("C", n, "a") for n in (131, 132, 133)]
    down = [page("C", n, "b") for n in (133, 132, 131)]
    assert sorting.pair_passes(up, down, False)["reversed"] is True
    assert sorting.pair_passes(up, list(reversed(down)), True)["reversed"] is False
    blanks = [page(blank=True) for _ in range(3)]
    assert sorting.pair_passes(blanks, blanks, True) == {"reversed": True, "by": "setup", "agree": 0, "disagree": 0}
    # two students on the same sheet number: position pairs them, numbers only confirm
    up = [page("C", 131, "a"), page("C", 131, "a")]
    down = [page("C", 131, "b"), page("C", 131, "b")]
    assert sorting.pair_passes(up, down, True)["by"] == "setup"


def test_whole_pass_turned_but_a_lone_sheet_kept():
    group = [page("C", n, upside=True) for n in range(5)]
    assert sorting.turned_pages(group) == {p["id"] for p in group}
    group = [page("C", n, upside=(n == 2)) for n in range(5)]
    assert sorting.turned_pages(group) == set()


def test_locating_a_skipped_page():
    up = [page("C", n, "a") for n in range(131, 137)]
    down = [page("C", n, "b") for n in (131, 132, 134, 135, 136)]  # 133's back went missing
    assert sorting.locate_gap(up, down) == 2


# ------------------------------------------------------------------ workloads


def nums(pkgs):
    return [[s["number"] for s in p["sheets"]] for p in pkgs]


def S(level, *ns):
    return [{"level": level, "number": n} for n in ns]


def test_workload_parsing_and_names():
    assert workloads.parse("3, 4, 3") == [3, 4, 3] == workloads.parse("3+4+3") == workloads.parse([3, 4, 3])
    assert workloads.parse("") == [] and workloads.describe([]) == "As handed in"
    assert workloads.describe([2, 3]) == "2 + 3" and workloads.describe([20]) == "2 booklets" and workloads.describe([3, 4, 3]) == "Thirds"
    assert workloads.parse("30") == [30] and workloads.parse([1] * 40) == [1] * 40
    for bad in ("0", "41", "a", "20,20,5"):
        with pytest.raises(ValueError):
            workloads.parse(bad)


def test_booklet_tied_workloads():
    assert workloads.anchored([3, 4, 3]) and workloads.anchored([2, 3]) and not workloads.anchored([20]) and not workloads.anchored([3])
    assert workloads.set_range([3, 4, 3], 134) == (1, 134, 137)
    assert workloads.set_range([2, 3], 136) == (0, 136, 137)
    assert nums(workloads.slice_sheets([3, 4, 3], S("C", *range(131, 141)))) == [[131, 132, 133], [134, 135, 136, 137], [138, 139, 140]]
    assert nums(workloads.slice_sheets([2, 3], S("C", *range(131, 136)))) == [[131, 132], [133, 134, 135]]
    assert nums(workloads.slice_sheets([20], S("C", *range(131, 151)))) == [list(range(131, 151))]
    p = workloads.slice_sheets([3, 4, 3], S("C", 131, 132, 133, 134))
    assert nums(p) == [[131, 132, 133], [134]] and p[1]["tags"] == ["part_set"]
    p = workloads.slice_sheets([10], S("C", 131, 132, 134))
    assert p[0]["missing"] == [133] and "missing" in p[0]["tags"]


def test_counting_on_workload_and_preview():
    p = workloads.slice_sheets([3], S("C", *range(131, 138)), pos=4)
    assert nums(p) == [[131, 132, 133], [134, 135, 136], [137]] and [x["index"] for x in p] == [4, 5, 6]
    assert workloads.preview([3, 4, 3], "C", 131) == ["C 131\u2013133", "C 134\u2013137"]
    assert workloads.preview([10], "C", 195) == ["C 195\u2013200", "D 1\u201310"]
    assert workloads.preview([], "C", 131) == []
    assert workloads.slice_sheets([], S("C", 131, 132))[0]["first"] == 131


# ------------------------------------------------------------------ print mapping


def settings(**kw):
    base = dict(print_reverse=False, print_swap_faces=False, print_rotate_first=False, print_rotate_second=False,
                print_mode="duplex", print_simplex_second_reverse=False, offset_first_x_mm=0.0, offset_first_y_mm=0.0,
                offset_second_x_mm=0.0, offset_second_y_mm=0.0)
    base.update(kw)
    return SimpleNamespace(**base)


def example():
    """The plan's worked example: C 131 normal, C 132 turned over, A 152 upside down."""
    def pg(code):
        return {"code": code, "side": code[-1], "width_pt": 612, "height_pt": 792}
    mk = lambda code, rot=0: [{"kind": "cross", "x": 0.2, "y": 0.3, "size": 0.05, "rot": rot, "code": code}]
    return [
        {"idx": 0, "up": pg("C131a"), "down": pg("C131b"), "up_marks": mk("C131a"), "down_marks": mk("C131b")},
        {"idx": 1, "up": pg("C132b"), "down": pg("C132a"), "up_marks": mk("C132b"), "down_marks": mk("C132a")},
        {"idx": 2, "up": pg("A152a"), "down": pg("A152b"), "up_marks": mk("A152a", 180), "down_marks": mk("A152b", 180)},
    ]


def codes(plan):
    return [(p["sheet"], p["slot"], p["page"]["code"]) for p in plan]


def test_print_file_matches_the_worked_example():
    plan = corrections.plan_print(example(), "first", "down", settings())
    assert codes(plan) == [(0, "first", "C131a"), (0, "second", "C131b"), (1, "first", "C132b"), (1, "second", "C132a"),
                           (2, "first", "A152a"), (2, "second", "A152b")]
    assert [p["marks"][0]["rot"] for p in plan] == [0, 0, 0, 0, 180, 180]  # the upside-down sheet prints upside down
    assert all(p["marks"][0]["code"] == p["page"]["code"] for p in plan)  # every page carries its own face's marks


def test_print_file_follows_how_the_stack_is_loaded():
    plan = corrections.plan_print(example(), "last", "down", settings())
    assert [c[0] for c in codes(plan)] == [2, 2, 1, 1, 0, 0]
    plan = corrections.plan_print(example(), "first", "up", settings())
    assert codes(plan)[:2] == [(0, "first", "C131b"), (0, "second", "C131a")]
    # turning the whole stack over (last on top, other face down) gives the reverse order with faces swapped
    plan = corrections.plan_print(example(), "last", "up", settings())
    assert codes(plan)[:2] == [(2, "first", "A152b"), (2, "second", "A152a")]


def test_printer_habits_from_setup():
    plan = corrections.plan_print(example(), "first", "down", settings(print_reverse=True, print_swap_faces=True))
    assert codes(plan)[:2] == [(2, "first", "A152b"), (2, "second", "A152a")]
    plan = corrections.plan_print(example(), "first", "down", settings(print_rotate_second=True))
    m = plan[1]["marks"][0]
    assert (round(m["x"], 3), round(m["y"], 3), m["rot"]) == (0.8, 0.7, 180) and plan[0]["marks"][0]["x"] == 0.2


def test_print_files_double_sided_and_one_side(tmp_path):
    from pypdf import PdfReader
    plan = corrections.plan_print(example(), "first", "down", settings())
    files = corrections.build_print(plan, tmp_path, "t", settings())
    assert [f[0] for f in files] == ["both"] and len(PdfReader(str(files[0][1])).pages) == 6
    one = settings(print_mode="simplex", print_swap_faces=True, print_reverse=True, print_rotate_second=True)
    plan = corrections.plan_print(example(), "last", "up", one)
    files = corrections.build_print(plan, tmp_path, "t", one)
    assert [f[0] for f in files] == ["first", "second"]
    assert all(len(PdfReader(str(f[1])).pages) == 3 for f in files)


def test_one_side_at_a_time_side_a_up(tmp_path, monkeypatch):
    """This printer's way, stack loaded side A up: every side B in stack order (the printer marks the side
    facing down), then the pile turned over and every side A in the same order, whatever an older
    printer's setup learnt; the turned-over sheet still gets the right marks on each side."""
    one = settings(print_mode="simplex", print_swap_faces=True, print_reverse=True, print_rotate_first=True)
    plan = corrections.plan_print(example(), "first", "down", one)
    written = []
    monkeypatch.setattr(corrections, "_draw", lambda c, m, w, h, ox, oy: written.append(m["code"]))
    files = corrections.build_print(plan, tmp_path, "t", one)
    firsts = [p["page"]["code"] for p in plan if p["slot"] == "first"]
    assert firsts == ["C131b", "C132b", "A152b"] and not any(p["rotate"] for p in plan)
    assert [f[0] for f in files] == ["first", "second"]  # written in that order: first file, then second
    assert written == ["C131b", "C132b", "A152b", "C131a", "C132a", "A152a"]
    assert plan[5]["marks"][0]["rot"] == 180  # the upside-down sheet keeps its turned marks


# ------------------------------------------------------------------ random stacks


FIRST = ["Maya", "Arjun", "Chloe", "Liam", "Ava", "Noah", "Zoe", "Ethan", "Mia", "Leo", "Isla", "Omar"]
LAST = ["Patel", "Singh", "Nguyen", "Brown", "Kim", "Lopez", "Chen", "Ali", "Khan", "Park", "Wong", "Diaz"]
LEVELS = ["A", "B", "C", "D", "E", "F"]


def random_stack(rng):
    """One random stack with every kind of mix-up: (faces, students, owner of each sheet)."""
    n_students = rng.randint(2, 7)
    names = rng.sample([(f, l) for f in FIRST for l in LAST], n_students)
    students = []
    for i, (f, l) in enumerate(names):
        lv = rng.choice(LEVELS)
        students.append({"id": i + 1, "name": f"{f} {l}", "short_name": "", "level": lv, "next_sheet": rng.randint(1, 190)})
    if rng.random() < 0.3:  # siblings or friends right next to each other
        a, b = rng.sample(students, 2)
        b["level"], b["next_sheet"] = a["level"], max(1, a["next_sheet"] + rng.randint(-3, 3))
    present = rng.sample(students, rng.randint(1, n_students))
    faces, truth = [], []
    for s in present:
        count = rng.randint(1, 8)
        lv, n = s["level"], s["next_sheet"]
        if rng.random() < 0.15:  # a repeat, up to two booklets back
            n = max(1, n - rng.randint(1, 20))
        if rng.random() < 0.1:  # some sheets skipped
            n += rng.randint(1, 5)
        elif rng.random() < 0.08:  # a booklet or two marked outside Kumark
            n += rng.randint(10, 20)
        seq = []
        for _ in range(count):
            seq.append((lv, n))
            lv, n = next_position(lv, n)
        if rng.random() < 0.15 and len(seq) > 2:  # shuffled pile
            rng.shuffle(seq)
        if rng.random() < 0.1 and len(seq) > 2:  # a missing sheet
            seq.pop(rng.randint(1, len(seq) - 2))
        fn, ln = s["name"].split()
        mode = rng.random()
        if mode < 0.08:
            written = ""  # name forgotten
        elif mode < 0.15:
            written = f"{fn} {rng.choice('ABCDEFGHJKLMNOPRSTW')}."  # misread initial
        elif mode < 0.27:
            written = fn  # first name only
        elif mode < 0.37:
            written = f"{fn} {ln}"  # full name
        elif mode < 0.42:
            written = f"{ln}, {fn}"  # surname first
        elif mode < 0.47:
            written = fn[:-1] + f" {ln[0]}."  # a letter missed
        elif mode < 0.52:
            written = f"{fn[0]}. {ln}"  # initial and surname
        else:
            written = f"{fn} {ln[0]}."
        own = s["name"] if rng.random() < 0.4 else ""
        own_from = 0 if rng.random() > 0.15 else rng.randint(1, max(1, len(seq) - 1))  # forgot it on the first sheets
        on = 0 if rng.random() > 0.1 else min(1, len(seq) - 1)
        for k, (l, m) in enumerate(seq):
            faces.append(sheet(l, m, written if k == on else "", own if k >= own_from else "",
                               turned=rng.random() < 0.05, upside=rng.random() < 0.05))
            truth.append(s["id"])
        if rng.random() < 0.08:
            faces.append(blank())
            truth.append(None)
    return faces, students, truth


def test_random_stacks_never_misfile():
    """Thousands of random stacks with every kind of mix-up: a page is either
    filed under the student it belongs to, or left for staff. Never wrong."""
    rng = random.Random(20261223)
    filed = left = 0
    for trial in range(2000):
        faces, students, truth = random_stack(rng)
        sheets, runs, res = sort(faces, students)
        o = owners(sheets, runs, res)
        for idx, sid in o.items():
            want = truth[idx]
            if sid is None:
                left += 1
            else:
                assert sid == want, (trial, idx, sid, want)
                filed += 1
    assert filed > 9 * left, (filed, left)  # nearly everything is filed automatically, even with these harsh mix-ups


def test_a_name_on_the_name_line_counts_as_a_name():
    # no staff name in the margin, but the student wrote theirs: filed, and not flagged as unnamed
    sheets, runs, res = sort([sheet("C", 131, own="Maya Patel"), sheet("C", 132, own="Maya Patel")])
    assert res[0]["student_id"] == 1 and res[0]["state"] == "auto" and "no_name" not in res[0]["tags"]
    # it still files the pile when the numbers don't help (a student with no position yet)
    st = STUDENTS + [{"id": 8, "name": "Leo Brown", "short_name": "", "level": "", "next_sheet": None}]
    sheets, runs, res = sort([sheet("D", 10, own="Leo Brown")], st)
    assert res[0]["student_id"] == 8 and "no_name" not in res[0]["tags"]
    # a Name line that matches nobody is flagged as hard to read, not as missing
    sheets, runs, res = sort([sheet("B", 91, own="Zxq"), sheet("B", 92, own="Zxq")])
    assert res[0]["student_id"] == 2 and res[0]["tags"] == ["name_unclear"]
    # and nothing anywhere is still "No name written"
    sheets, runs, res = sort([sheet("B", 91), sheet("B", 92)])
    assert res[0]["tags"] == ["no_name"]


def test_every_name_on_the_pile_counts():
    # no margin name and no Name line on the first sheet, but on the second: the whole pile is hers
    sheets, runs, res = sort([sheet("C", 131), sheet("C", 132, own="Maya Patel"), sheet("C", 133, own="Maya Patel")])
    assert owners(sheets, runs, res) == {0: 1, 1: 1, 2: 1}
    # a look-alike margin name settled by the full name on the Name line
    st = STUDENTS + [{"id": 7, "name": "Maya Peters", "short_name": "", "level": "C", "next_sheet": 140}]
    sheets, runs, res = sort([sheet("C", 131, "Maya P.", own="Maya Patel"), sheet("C", 132, own="Maya Patel")], st)
    assert res[0]["student_id"] == 1 and res[0]["state"] == "auto"
    # the margin and the Name line name different students: staff decide
    sheets, runs, res = sort([sheet("C", 131, "Maya P.", own="Arjun Singh")])
    assert res[0]["state"] == "unsure" and set(res[0]["suggestions"]) == {1, 2}


def test_sheet_numbers_allow_skipped_booklets_and_repeats():
    # nobody else near: a pile two booklets ahead, or a booklet back, is still found
    for n, tag in ((151, None), (121, "repeat"), (105, "repeat")):
        sheets, runs, res = sort([sheet("C", n), sheet("C", n + 1)])
        assert res[0]["student_id"] == 1, n
        assert tag is None or tag in res[0]["tags"]
    # further than three booklets with no name: left for staff
    sheets, runs, res = sort([sheet("C", 170), sheet("C", 171)])
    assert res[0]["student_id"] is None
    # with a name, much further is still filed, flagged
    sheets, runs, res = sort([sheet("C", 175, "Maya P.")])
    assert res[0]["student_id"] == 1 and "numbers_differ" in res[0]["tags"]
    # two students within reach and no name: staff choose, best fit first
    st = STUDENTS + [{"id": 7, "name": "Mia Khan", "short_name": "", "level": "C", "next_sheet": 150}]
    sheets, runs, res = sort([sheet("C", 145), sheet("C", 146)], st)
    assert res[0]["state"] == "unsure" and res[0]["suggestions"][:2] == [7, 1]


def test_fit_is_graded_by_distance():
    exp = ("C", 131)
    f = lambda n: sorting.seq_fit(("C", n), exp)[0]
    assert f(131) == 1.0 > f(132) > f(140) > f(141) > f(161) > 0 == f(162)
    assert f(130) > f(121) > f(120) > f(101) > 0 == f(100)
    assert sorting.seq_fit(("D", 1), ("C", 200)) == (0.75, "skipped")  # one ahead, across levels


def test_a_clear_name_wins_over_far_sheet_numbers():
    # review work 100 sheets back: the name decides, and the pile is flagged
    for kw in ({"name": "Maya P."}, {"own": "Maya Patel"}):
        sheets, runs, res = sort([sheet("C", 31, **kw), sheet("C", 32, **kw)])
        assert res[0]["student_id"] == 1 and res[0]["state"] == "auto" and "numbers_differ" in res[0]["tags"], kw
    # a full name still wins when another Maya is due at those very sheets
    st = STUDENTS + [{"id": 7, "name": "Maya Kim", "short_name": "", "level": "C", "next_sheet": 31}]
    sheets, runs, res = sort([sheet("C", 31, "Maya Patel")], st)
    assert res[0]["student_id"] == 1 and "numbers_differ" in res[0]["tags"]
    # but "Maya P." fits two Maya P.s: then the numbers decide
    st = STUDENTS + [{"id": 7, "name": "Maya Peters", "short_name": "", "level": "C", "next_sheet": 31}]
    sheets, runs, res = sort([sheet("C", 31, "Maya P.")], st)
    assert res[0]["student_id"] == 7 and "same_name" in res[0]["tags"]
    # and an initial that doesn't fit the student due there is asked about, not trusted
    st = STUDENTS + [{"id": 7, "name": "Maya Kim", "short_name": "", "level": "C", "next_sheet": 31}]
    sheets, runs, res = sort([sheet("C", 31, "Maya P.")], st)
    assert res[0]["state"] == "unsure" and set(res[0]["suggestions"]) == {1, 7}
