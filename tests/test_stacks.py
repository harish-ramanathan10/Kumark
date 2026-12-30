"""Stacks end to end over real HTTP, in demo mode: scan, read, sort, review, print."""
import io
import zipfile
import json
import sqlite3
import subprocess
import time

import pytest
from pypdf import PdfReader
from station import config, db, samples, setup, stacks, submissions, sorting
from test_api import http  # noqa: F401  (fixture)


def signin(http):
    http("/api/auth/signup", {"name": "Instructor One", "email": "one@example.com", "password": "password123", "centre_name": "Test Centre"})


def students(http):
    ids = {}
    for name, level, nxt, w in (("Maya Patel", "C", 131, "2,3"), ("Arjun Singh", "B", 91, ""), ("Chloe Nguyen", "C", 66, "10")):
        ids[name] = http("/api/students", {"name": name, "level": level, "next_sheet": nxt, "workload": w})["id"]
    return ids


def wait(http, sid, timeout=120):
    t0 = time.time()
    while time.time() - t0 < timeout:
        s = http(f"/api/stacks/{sid}")
        assert not (s.get("scan") or {}).get("step") == "error", s["scan"]
        if not s.get("scan") and s["status"] not in ("uploading", "reading", "sorting") and not submissions.busy_job("stack", sid) and not submissions.busy_job("summaries", sid):
            return s
        time.sleep(0.2)
    raise AssertionError("stack timed out")


def review_all(http, sid):
    """Next workbook until the stack is done; checks the order on the way."""
    order = http(f"/api/review/order?stack={sid}")["items"]
    seen = []
    cur = order[0]["id"] if order else None
    while cur:
        r = http(f"/api/submissions/{cur}/reviewed", {})
        seen.append(r["submission"]["student_id"])
        cur = r["next"]["id"] if r["next"] and r["next"]["stack_id"] == sid else None
        if r["stack_done"]:
            assert r["stack"]["status"] == "ready" and cur is None
    # a student's workbooks come one after another
    assert all(seen.index(x) == i or seen[i - 1] == x for i, x in enumerate(seen))
    return seen


def upload(http, files, part=1, sid=None):
    if sid is None:
        sid = http("/api/stacks", {})["id"]
    for p, pdf in files:
        http(f"/api/stacks/{sid}/files?part={part}&pass={p}&filename=scan{p}.pdf", raw=pdf, ctype="application/pdf")
    return sid


PILES = [
    {"name": "Maya Patel", "write": "Maya P.", "level": "C", "first": 131, "count": 3},
    {"name": "Arjun Singh", "write": "Arjun S.", "level": "B", "first": 91, "count": 2, "perfect": True, "blank_after": True},
    {"name": "Chloe Nguyen", "write": "Chloe N.", "level": "C", "first": 66, "count": 2, "upside_down": [67], "turned": [66]},
]


@pytest.mark.parametrize("mode", ["one_side", "both_sides"])
def test_stack_from_scan_to_print(http, mode, monkeypatch):
    monkeypatch.setattr(config.get_settings().__class__, "x", None, raising=False)
    signin(http)
    ids = students(http)
    http("/api/settings", {"scanner_mode": mode})
    sid = upload(http, samples.stack_pdfs(PILES, mode, second_reversed=True, seed=3))
    s = http(f"/api/stacks/{sid}/start", {})
    assert s["status"] == "reading"
    s = wait(http, sid)
    assert s["status"] == "review", s["items"]
    assert s["counts"] == {**s["counts"], "sheets": 8, "students": 3, "packages": 4}
    names = [p["student_name"] for p in s["packages"]]
    assert names == ["Maya Patel", "Maya Patel", "Arjun Singh", "Chloe Nguyen"]  # in the order received
    maya = [p for p in s["packages"] if p["student_name"] == "Maya Patel"]
    assert [(p["first_sheet"], p["sheet_count"]) for p in maya] == [(131, 2), (133, 1)] and "part_set" in maya[1]["tags"]
    chloe = s["packages"][-1]
    assert {"turned", "upside_down"} <= set(chloe["tags"])
    blank = [sh for sh in s["sheets"] if "blank" in sh["tags"]]
    assert len(blank) == 1 and blank[0]["package_id"] is None
    if mode == "one_side":
        assert s["pairing"]["1"]["reversed"] is True
    # every package reads like a worksheet; the turned sheet is in sheet order, the upside-down one marked so
    w = http(f"/api/submissions/{chloe['id']}")
    assert [p["sheet_label"] for p in w["pages"]] == ["C 66 a", "C 66 b", "C 67 a", "C 67 b"]
    assert all(m["rot"] == 180 for p in w["pages"] if p["upside_down"] for m in p["marks"]) and any(p["upside_down"] for p in w["pages"])
    assert w["summary"].get("headline")
    # review feeds one workbook at a time, a student's workbooks together, then Print marking opens
    assert not s["can_print"] and s["print_reason"] == "Review every workbook first."
    http(f"/api/stacks/{sid}/print-marking", {"top": "first", "face": "down"}, expect=400)
    review_all(http, sid)
    s = http(f"/api/stacks/{sid}")
    assert s["status"] == "ready" and s["can_print"]
    r = http(f"/api/stacks/{sid}/print-marking", {"top": "first", "face": "down"})
    assert len(r["files"]) == 1 and r["sheets"] == 8 and r["stack"]["status"] == "printed"
    assert all(p["status"] == "approved" for p in r["stack"]["packages"])
    st = http(f"/api/students/{ids['Maya Patel']}")
    assert (st["level"], st["next_sheet"]) == ("C", 134)
    pdf, _ = http(r["files"][0]["url"])
    reader = PdfReader(__import__("io").BytesIO(pdf))
    assert len(reader.pages) == 16  # two pages for every sheet, the blank sheet included
    # one side at a time: two files of eight pages each
    http("/api/settings", {"print_mode": "simplex"})
    r = http(f"/api/stacks/{sid}/print", {"top": "last", "face": "up"})
    assert [f["part"] for f in r["files"]] == ["first", "second"]
    assert config.get_settings().load_top == "last"


def test_print_pages_carry_each_face_marks_where_they_were_read(http):
    """The overlay maps onto the scan: every mark on a print page sits on that
    face's question number (turned round for an upside-down sheet)."""
    signin(http)
    students(http)
    sid = upload(http, samples.stack_pdfs(PILES, "one_side", second_reversed=False, second_upside_down=True, seed=5))
    http(f"/api/stacks/{sid}/start", {})
    s = wait(http, sid)
    for p in s["packages"]:
        http(f"/api/submissions/{p['id']}/approve", {})
    sheets = stacks.print_sheets(sid)
    plan = __import__("station.corrections", fromlist=["x"]).plan_print(sheets, "first", "down", config.get_settings())
    checked = circles = 0
    for pg in plan:
        if not pg["page"]:
            continue
        qs = {q["id"]: q for q in db.q("SELECT id, number_box FROM question WHERE page_id=?", (pg["page"]["id"],))}
        up = db.one("SELECT upside_down FROM page WHERE id=?", (pg["page"]["id"],))["upside_down"]
        for m in pg["marks"]:
            if m["kind"] in ("cross", "triangle", "tick") and m["question_id"] in qs:
                b = json.loads(qs[m["question_id"]]["number_box"])
                assert abs(m["x"] - (b[1] + b[3]) / 2000) < 1e-6 and abs(m["y"] - (b[0] + b[2]) / 2000) < 1e-6
                assert m["rot"] == (180 if up else 0)
                checked += 1
            if m["kind"] == "circle":  # the grade circle sits on the printed grade box, top right of an upright front
                assert (m["x"] > 0.5 and m["y"] < 0.3) if not up else (m["x"] < 0.5 and m["y"] > 0.7), (pg["page"]["id"], m)
                circles += 1
    assert checked > 5 and circles >= 3


def test_passes_that_dont_match_block_the_stack_until_rescanned(http):
    signin(http)
    students(http)
    files = samples.stack_pdfs(PILES[:1], "one_side", second_reversed=False, seed=1)
    short = samples.stack_pdfs([{**PILES[0], "count": 2}], "one_side", second_reversed=False, seed=1)
    sid = upload(http, [files[0], short[1]])
    http(f"/api/stacks/{sid}/start", {})
    s = wait(http, sid)
    assert s["status"] == "blocked" and "first pass has 3 pages and the second has 2" in s["problem"]["message"]
    assert not s["can_print"]
    upload(http, [files[1]], sid=sid)  # rescan the second pass
    http(f"/api/stacks/{sid}/start", {})
    s = wait(http, sid)
    assert s["status"] == "review" and not s["problem"]
    # an odd page count in a two-sided scan is refused straight away
    http("/api/settings", {"scanner_mode": "both_sides"})
    sid2 = http("/api/stacks", {})["id"]
    odd = samples.pdf_from([samples.render_page("C", 1, "a", __import__("random").Random(1), "X")], "odd")
    r = http(f"/api/stacks/{sid2}/files?part=1&pass=0", raw=odd, ctype="application/pdf", expect=400)
    assert "odd number" in r["error"]


def test_sort_out_actions(http):
    signin(http)
    ids = students(http)
    piles = [
        {"name": "Maya Patel", "write": "Maya P.", "level": "C", "first": 131, "count": 2},
        {"name": "Zara Quinn", "write": "Zara Q.", "level": "D", "first": 5, "count": 2},
        {"name": "Arjun Singh", "write": "", "own": "", "level": "F", "first": 40, "count": 1},
    ]
    sid = upload(http, samples.stack_pdfs(piles, "one_side", seed=2))
    http(f"/api/stacks/{sid}/start", {})
    s = wait(http, sid)
    assert s["status"] == "sort" and not s["can_print"]
    runs = {r["start"]: r for r in s["runs"]}
    assert runs[0]["state"] == "auto" and runs[2]["state"] == "unknown" and runs[4]["state"] == "unknown"
    assert {"new": "Zara Q."} in runs[2]["suggestions"]
    # a new student straight from the Sort out list
    s = http(f"/api/stacks/{sid}/assign", {"run_id": runs[2]["id"], "new_name": "Zara Quinn"})
    assert any(p["student_name"] == "Zara Quinn" for p in s["packages"])
    s = http(f"/api/stacks/{sid}/assign", {"run_id": runs[4]["id"], "student_id": ids["Arjun Singh"]})
    assert s["status"] == "review" and len(s["packages"]) == 3
    # start a new pile at Maya's second sheet, then join it back
    s = http(f"/api/stacks/{sid}/split", {"sheet": 1})
    new = next(r for r in s["runs"] if r["start"] == 1)
    assert len([p for p in s["packages"] if p["student_name"] == "Maya Patel"]) == 1  # the new pile is Maya's next sheet: filed to her
    s = http(f"/api/stacks/{sid}/join", {"run_id": new["id"]})
    assert [(r["start"], r["end"]) for r in s["runs"]][0] == (0, 1)
    http(f"/api/stacks/{sid}/split", {"sheet": 0}, expect=400)
    # an approved package can't be changed by re-sorting, and nothing changes
    maya = next(p for p in s["packages"] if p["student_name"] == "Maya Patel")
    http(f"/api/submissions/{maya['id']}/approve", {})
    before = http(f"/api/stacks/{sid}")["runs"]
    r = http(f"/api/stacks/{sid}/assign", {"run_id": before[0]["id"], "student_id": ids["Chloe Nguyen"]}, expect=400)
    assert "already approved" in r["error"]
    assert http(f"/api/stacks/{sid}")["runs"] == before
    http(f"/api/submissions/{maya['id']}/delete", {}, expect=400)  # packages belong to the stack


def test_duplicates_part_sets_and_approve_all(http):
    signin(http)
    ids = students(http)
    files = samples.stack_pdfs([PILES[0]], "both_sides", seed=4)
    http("/api/settings", {"scanner_mode": "both_sides"})
    pdf = files[0][1]
    # the same sheet scanned twice: duplicate the first sheet's two pages
    import io
    from pypdf import PdfWriter
    rd = PdfReader(io.BytesIO(pdf))
    wr = PdfWriter()
    for i in (0, 1, 0, 1, 2, 3, 4, 5):
        wr.add_page(rd.pages[i])
    wr.add_metadata({"/Subject": rd.metadata["/Subject"].replace('{"pages":[', '{"pages":[', 1)})
    truth = json.loads(rd.metadata["/Subject"][len("kumark-sample:"):])["pages"]
    wr.add_metadata({"/Subject": "kumark-sample:" + json.dumps({"pages": [truth[i] for i in (0, 1, 0, 1, 2, 3, 4, 5)]})})
    out = io.BytesIO(); wr.write(out)
    sid = upload(http, [(0, out.getvalue())])
    http(f"/api/stacks/{sid}/start", {})
    s = wait(http, sid)
    dup = next(i for i in s["items"] if i["kind"] == "dup")
    assert s["status"] == "sort" and dup["sheet"] == 1
    s = http(f"/api/stacks/{sid}/decide", {"kind": "dup", "sheet": 1, "choice": "same"})
    assert s["status"] == "review" and "left_out" in s["sheets"][1]["tags"]
    maya = [p for p in s["packages"]]
    assert [(p["first_sheet"], p["sheet_count"]) for p in maya] == [(131, 2), (133, 1)]
    s = http(f"/api/stacks/{sid}/merge", {"package_id": maya[1]["id"]})
    assert [(p["first_sheet"], p["sheet_count"]) for p in s["packages"]] == [(131, 3)]
    sheets = stacks.print_sheets(sid)
    assert [x["idx"] for x in sheets] == [0, 2, 3]  # the second scan of the same sheet isn't printed


def test_workloads_and_name_clashes(http):
    signin(http)
    a = http("/api/students", {"name": "Maya Patel", "level": "C", "next_sheet": 131, "workload": "3+4+3"})
    assert a["workload"] == [3, 4, 3] and a["workload_label"] == "Thirds" and a["write_name"] == "Maya P."
    assert a["next_packages"] == ["C 131\u2013133", "C 134\u2013137"]
    assert http("/api/students/check-name", {"name": "Maya Peters"})["clashes"] == ["Maya Patel"]
    assert http("/api/students/check-name", {"name": "Maya Peters", "short_name": "Maya Pe."})["clashes"] == []
    http("/api/students", {"name": "X", "workload": "0"}, expect=400)
    b = http(f"/api/students/{a['id']}", {"workload": "", "short_name": "Maya Pa."})
    assert b["workload"] == [] and b["write_name"] == "Maya Pa." and b["next_packages"] == []


def test_printer_setup(http):
    signin(http)
    http("/api/settings", {"ai_provider": "demo", "scanner_mode": "one_side"})
    pdf, h = http("/api/setup/test-sheets.pdf")
    assert len(PdfReader(__import__("io").BytesIO(pdf)).pages) == 6
    for p, f in setup.simulated_scan("one_side", second_reversed=False, turn={"3a", "3b"}):
        http(f"/api/setup/scan?pass={p}", raw=f, ctype="application/pdf")
    r = http("/api/setup/check", {})
    assert r["ok"] and r["second_pass_reversed"] is False and r["sheets"][2]["up_upside_down"]
    assert config.get_settings().scan_second_pass_reversed is False
    m = http("/api/setup/marks", {"attempt": 1})
    pdf, _ = http(m["files"][0]["url"])
    assert len(PdfReader(__import__("io").BytesIO(pdf)).pages) == 6
    # a printer that reverses the stack and turns the second page
    r = http("/api/setup/answer", {"q1": "3a", "q2": "3b", "q2_upside": True, "a_x": -1.5})
    st = r["settings"]
    assert st["print_reverse"] and st["print_rotate_second"] and not st["print_swap_faces"] and st["offset_first_x_mm"] == -1.5
    assert st["offset_a_x_mm"] == -1.5 and st["offset_b_x_mm"] == 0 and not r["done"]
    # saving the same answer about the same print again replaces it: nothing flips back, the shift is what was typed
    r = http("/api/setup/answer", {"q1": "3a", "q2": "3b", "q2_upside": True, "a_x": -1.5, "attempt": 1})
    st = r["settings"]
    assert st["print_reverse"] and st["print_rotate_second"] and st["offset_first_x_mm"] == -1.5
    # the second try: right faces, staff fine-tune the shift from where it is: saved, done, check it again
    http("/api/setup/marks", {"attempt": 2})
    r = http("/api/setup/answer", {"q1": "1a", "q2": "1b", "q3": "3a", "a_x": -2, "b_y": 0.5, "attempt": 2})
    st = r["settings"]
    assert st["offset_a_x_mm"] == -2.0 and st["offset_b_y_mm"] == 0.5 and st["print_reverse"] and r["done"] and r["recheck"]
    http("/api/setup/marks", {"attempt": 2})
    r = http("/api/setup/answer", {"q1": "1a", "q2": "1b", "q3": "3a", "a_x": "-2", "a_y": "", "attempt": 2})
    assert r["done"] and not r["recheck"] and r["settings"]["setup_done"] and r["settings"]["offset_a_x_mm"] == -2.0
    assert r["settings"]["offset_b_y_mm"] == 0.5  # left out: kept
    # the shift can be set straight from Settings, by side; a printer that swaps faces stores side A on the second slot
    st = http("/api/settings", {"print_swap_faces": True, "offset_a_y_mm": 3, "offset_b_x_mm": "-1.25"})
    assert st["offset_second_y_mm"] == 3 and st["offset_a_y_mm"] == 3 and st["offset_first_x_mm"] == -1.2 and st["offset_b_x_mm"] == -1.2
    http("/api/settings", {"offset_a_x_mm": "far"}, expect=400)
    http("/api/settings", {"print_swap_faces": False})
    r = http("/api/setup/answer", {"q1": "1a", "q2": "1b", "q3": "3b", "attempt": 2})
    assert "Skip Blank Page" in r["advice"][0]
    http("/api/setup/reset", {})
    assert not config.get_settings().print_reverse
    http("/api/settings", {"scanner_mode": "sideways"}, expect=400)


def test_database_from_2_2_is_upgraded(tmp_path, kumark):
    old = subprocess.run(["git", "show", "8317748:station/db.py"], capture_output=True, text=True, check=True).stdout
    ns = {"__name__": "old_db"}
    exec(old.split("_local = threading.local()")[0].replace("from . import config", ""), ns)
    path = config.DATA / "kumark.db"
    db.close()
    con = sqlite3.connect(path)
    con.executescript(ns["SCHEMA"])
    con.execute("INSERT INTO student (name, level, next_sheet, created_at) VALUES ('Old Student', 'C', 5, 0)")
    con.execute("INSERT INTO submission (student_id, pdf_path, status, created_at) VALUES (1, '', 'approved', 0)")
    con.execute("INSERT INTO page (submission_id, page_no, image_path) VALUES (1, 1, 'x.png')")
    con.execute("INSERT INTO question (page_id, submission_id, position, number, mark, ai_mark) VALUES (1, 1, 0, '1', 1, 1)")
    con.commit(); con.close()
    assert db.one("SELECT name FROM student")["name"] == "Old Student"
    assert db.one("SELECT submission_id FROM page")["submission_id"] == 1
    notnull = {r[1]: r[3] for r in db.connect().execute("PRAGMA table_info(page)")}
    assert notnull["submission_id"] == 0 and "stack_id" in notnull
    db.run("INSERT INTO page (page_no, image_path) VALUES (1, 'y.png')")  # a page with no worksheet yet
    assert db.one("SELECT COUNT(*) n FROM question")["n"] == 1
    assert db.one("SELECT kind FROM submission")["kind"] == "upload"


@pytest.mark.parametrize("mode", ["one_side", "both_sides"])
def test_test_stack_generator(http, mode, monkeypatch):
    monkeypatch.setenv("KUMARK_DEMO_SCAN_DELAY", "0")
    monkeypatch.setenv("KUMARK_DEMO_FLIP", "0")
    signin(http)
    http("/api/test-stack", {"options": {}, "action": "create"}, expect=400)  # no students yet
    students(http)
    http("/api/settings", {"scanner_mode": mode})
    neat = {k: 0 for k in ("shuffle", "turned", "upside", "blank", "missing", "repeat", "no_name", "name_later", "name_forms", "misspell", "own_name")}
    r = http("/api/test-stack", {"options": {**neat, "count": 3, "sheets_min": 2, "sheets_max": 3, "seed": 5}, "action": "create"})
    s = wait(http, r["id"])
    assert s["status"] == "review", s["items"]
    assert sorted({p["student_name"] for p in s["packages"]}) == sorted(x["name"] for x in r["notes"]["students"])
    assert s["counts"]["sheets"] == r["notes"]["sheets"]
    # a scrambled stack still reads, and every package it files belongs to a student in the stack
    r = http("/api/test-stack", {"options": {"shuffle": 60, "turned": 30, "upside": 30, "blank": 40, "name_forms": 90, "count": 3, "seed": 11}, "action": "create"})
    s = wait(http, r["id"])
    assert s["status"] in ("review", "sort"), s["status"]
    assert {p["student_name"] for p in s["packages"]} <= {x["name"] for x in r["notes"]["students"]}
    z, _ = http("/api/test-stack", {"options": {"count": 2, "seed": 2}, "action": "download"})
    names = zipfile.ZipFile(io.BytesIO(z)).namelist()
    assert "answer_key.txt" in names and len([n for n in names if n.endswith(".pdf")]) == (2 if mode == "one_side" else 1)


def test_test_stacks_never_reuse_earlier_sheets(http, monkeypatch):
    monkeypatch.setenv("KUMARK_DEMO_SCAN_DELAY", "0")
    monkeypatch.setenv("KUMARK_DEMO_FLIP", "0")
    signin(http)
    students(http)
    neat = {k: 0 for k in ("shuffle", "turned", "upside", "blank", "missing", "repeat", "no_name", "name_later", "name_forms", "misspell", "own_name")}
    seen = set()
    for seed in (1, 2):
        r = http("/api/test-stack", {"options": {**neat, "count": 3, "seed": seed}, "action": "create"})
        s = wait(http, r["id"])
        assert not [i for i in s["items"] if i["kind"] == "already"], s["items"]
        idents = {sh["label"] for sh in s["sheets"] if sh["label"]}
        assert idents and not idents & seen  # the second stack carries on where the first left off
        seen |= idents
        for p in s["packages"]:
            http(f"/api/submissions/{p['id']}/approve", {})
    # a sheet handed in twice is asked about, never filed under someone else
    r = http("/api/test-stack", {"options": {**neat, "repeat": 100, "count": 3, "seed": 9}, "action": "create"})
    s = wait(http, r["id"])
    assert any(i["kind"] == "dup" for i in s["items"]), s["items"]
    assert {p["student_name"] for p in s["packages"]} <= {x["name"] for x in r["notes"]["students"]}


def test_generated_pages_fit_each_level():
    import random
    for lv, n, skill in [("3A", 20, "Adding up to 3"), ("A", 150, "Subtraction"), ("C", 50, "Multiplication"), ("C", 150, "Division with remainders"),
                         ("E", 50, "Adding fractions"), ("G", 150, "Solving equations"), ("I", 150, "Factorising"), ("N", 10, "Differentiation")]:
        _, t = samples.render_page(lv, n, "a", random.Random(1), "Maya Patel")
        assert t["topic"] == skill and len(t["grade_table"]) == 5 and t["questions"]
        assert all(0 <= v <= 1000 for q in t["questions"] for v in q["box_2d"])
        _, b = samples.render_page(lv, n, "b", random.Random(1), "Maya Patel")
        assert b["grade_table"] == [] and b["questions"]


@pytest.mark.parametrize("mode", ["one_side", "both_sides"])
def test_scan_stack_then_print_marking(http, mode, monkeypatch):
    """Scan stack drives the (demo) scanner, reading starts by itself, and Print marking approves and prints."""
    monkeypatch.setenv("KUMARK_DEMO_SCAN_DELAY", "0")
    monkeypatch.setenv("KUMARK_DEMO_FLIP", "0.2")
    signin(http)
    http("/api/stacks/scan", {}, expect=400)  # no scanner chosen yet
    http("/api/settings", {"scanner_device": "demo", "printer_name": "Demo printer", "scanner_mode": mode})
    s = http("/api/settings")
    assert s["scanner_ready"] and s["printer_ready"]
    http("/api/stacks/scan", {}, expect=400)  # no students yet
    students(http)
    st = http("/api/stacks/scan", {})
    assert st["scan"]["step"] == "scanning"
    seen = set()
    for _ in range(400):
        st = http(f"/api/stacks/{st['id']}")
        if st["scan"]:
            seen.add(st["scan"]["step"])
            assert st["scan"]["step"] != "error", st["scan"]
        elif st["status"] not in ("uploading", "reading", "sorting"):
            break
        time.sleep(0.05)
    if mode == "one_side":
        assert "flip" in seen
    assert st["status"] in ("review", "sort"), st["status"]
    for _ in range(5):  # settle any piles the scrambled demo stack left open
        it = next((i for i in st["items"] if i.get("blocking")), None)
        if not it:
            break
        if it["kind"] == "run":
            st = http(f"/api/stacks/{st['id']}/assign", {"run_id": it["run_id"], "student_id": it["suggestions"][0]["id"] if it.get("suggestions") else 1})
        else:
            st = http(f"/api/stacks/{st['id']}/decide", {"sheet": it["sheet"], "kind": it["kind"], "choice": it["choices"][-1][0]})
    st = http(f"/api/stacks/{st['id']}")
    assert not any(i.get("blocking") for i in st["items"]), st["items"]
    review_all(http, st["id"])
    r = http(f"/api/stacks/{st['id']}/print-marking", {"top": "first", "face": "down"})
    assert r["printed"] is True and r["stack"]["status"] == "printed"
    assert all(p["status"] == "approved" for p in r["stack"]["packages"])
    assert list((config.dirs()["corrections"] / "demo_printer").glob(f"stack_{st['id']}*.pdf"))


def test_print_marking_waits_for_sort_out(http):
    signin(http)
    students(http)
    sid = upload(http, samples.stack_pdfs(PILES, "one_side", second_reversed=True, seed=3))
    http(f"/api/stacks/{sid}/start", {})
    s = wait(http, sid)
    review_all(http, sid)
    r = http(f"/api/stacks/{sid}/print-marking", {"top": "first", "face": "down"})
    assert r["printed"] is False and r["files"] and r["stack"]["status"] == "printed"  # no printer: a print file to open
    assert all(p["status"] == "approved" for p in r["stack"]["packages"])


def test_printer_setup_scans_with_the_scanner(http):
    signin(http)
    http("/api/setup/scan-device", {"pass": 1}, expect=400)  # no scanner chosen
    http("/api/settings", {"scanner_device": "demo", "scanner_mode": "one_side"})
    http("/api/setup/scan-device", {"pass": 1})
    http("/api/setup/scan-device", {"pass": 2})
    assert http("/api/setup/check", {})["ok"]


def test_answers_to_check_belong_to_their_stack(http):
    signin(http)
    students(http)
    sid = upload(http, samples.stack_pdfs(PILES, "one_side", second_reversed=True, seed=3))
    http(f"/api/stacks/{sid}/start", {})
    wait(http, sid)
    every = http("/api/review")["items"]
    mine = http(f"/api/review?stack={sid}")["items"]
    assert mine and all(i["stack_id"] == sid for i in mine) and len(mine) == len([i for i in every if i["stack_id"] == sid])
    assert http(f"/api/review?stack={sid + 99}")["items"] == []


def test_review_feeds_every_stack_in_order(http, monkeypatch):
    monkeypatch.setenv("KUMARK_DEMO_SCAN_DELAY", "0")
    monkeypatch.setenv("KUMARK_DEMO_FLIP", "0")
    signin(http)
    students(http)
    neat = {k: 0 for k in ("shuffle", "turned", "upside", "blank", "missing", "repeat", "no_name", "name_later", "name_forms", "misspell", "own_name")}
    a = wait(http, http("/api/test-stack", {"options": {**neat, "count": 3, "sheets_min": 2, "sheets_max": 4, "seed": 1}, "action": "create"})["id"])
    b = wait(http, http("/api/test-stack", {"options": {**neat, "count": 3, "sheets_min": 2, "sheets_max": 4, "seed": 2}, "action": "create"})["id"])
    order = http("/api/review/order")["items"]
    stacks_seen = [o["stack_id"] for o in order]
    assert stacks_seen == sorted(stacks_seen) and set(stacks_seen) == {a["id"], b["id"]}  # the older stack first, never mixed
    assert http("/api/overview")["to_review"] == len(order)
    # Next workbook goes through stack A, then says it's done; stack B is untouched
    seen = review_all(http, a["id"])
    assert len(seen) == len(a["packages"])
    assert http(f"/api/stacks/{a['id']}")["can_print"] and not http(f"/api/stacks/{b['id']}")["can_print"]
    left = http("/api/review/order")["items"]
    assert left and all(o["stack_id"] == b["id"] for o in left)
    # a reviewed workbook can't be reviewed twice, and changing a printed one sends it back to review
    http(f"/api/submissions/{a['packages'][0]['id']}/reviewed", {}, expect=400)
    http(f"/api/stacks/{a['id']}/print-marking", {"top": "first", "face": "down"})
    http(f"/api/submissions/{a['packages'][0]['id']}/reopen", {})
    assert http(f"/api/stacks/{a['id']}")["status"] == "review"
    assert http(f"/api/review/order?stack={a['id']}")["items"][0]["id"] == a["packages"][0]["id"]


def test_a_new_students_sheet_is_learnt_not_guessed(kumark):
    from station import students as st_mod
    s = st_mod.create({"name": "Leo Brown", "level": "C"})  # level only: where in C isn't known yet
    assert s["sheet_known"] == 0
    rows = stacks._students()
    assert stacks._expected(0, [r for r in rows if r["id"] == s["id"]]) == {s["id"]: None}
    s = st_mod.update(s["id"], {"next_sheet": 40})
    assert s["sheet_known"] == 1
    s = st_mod.update(s["id"], {"level": "D"})  # moved up a level: the sheet in it is learnt again
    assert s["sheet_known"] == 0
    assert st_mod.create({"name": "Mia Kim", "level": "B", "next_sheet": 12})["sheet_known"] == 1


def test_a_stack_with_no_worksheets_says_so(kumark):
    from station import db
    sid = db.insert("stack", {"status": "review", "created_at": 0})
    stacks.update_status(sid)
    assert db.one("SELECT status FROM stack WHERE id=?", (sid,))["status"] == "empty"


def test_scanning_types(http):
    signin(http)
    for t, mode, rev in (("both", "both_sides", None), ("flip_same", "one_side", False), ("flip_reversed", "one_side", True)):
        s = http("/api/settings", {"scan_type": t})
        assert s["scan_type"] == t and s["scanner_mode"] == mode and (rev is None or s["scan_second_pass_reversed"] is rev)
    assert http("/api/settings", {"scan_type": "sideways"}, expect=400)
    # a feeder whose backs come out in the same order as the fronts
    students(http)
    http("/api/settings", {"scan_type": "flip_same"})
    sid = upload(http, samples.stack_pdfs(PILES, "one_side", second_reversed=False, seed=8))
    http(f"/api/stacks/{sid}/start", {})
    s = wait(http, sid)
    assert s["status"] == "review" and s["counts"]["packages"] == 4
    # sheets with no numbers to go by (setup pages) are paired the way the setting says
    up = [{"level": "", "sheet_number": None}] * 3
    assert sorting.pair_passes(up, up, False)["by"] == "setup" and sorting.pair_passes(up, up, True)["reversed"] is True
