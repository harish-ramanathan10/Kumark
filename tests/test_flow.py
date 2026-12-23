"""End-to-end batch in simulated mode: scan both sides, grade, review, print."""
import time

from station import batches, db, samples, students, templates


def wait(bid, statuses, timeout=180):
    t0 = time.time()
    while time.time() - t0 < timeout:
        b = batches.get(bid)
        if b["status"] in statuses and not b["running"]:
            return b
        time.sleep(0.2)
    raise AssertionError(f"timeout, last status {b['status']}: {b['message']}")


def test_full_batch(station):
    samples.install_samples({"C": range(131, 136)})
    st = students.create("Maya P.", "C", 131, "Grade 3")
    b = batches.create(st["id"], 131, 5, 2)
    batches.start_scan(b["id"], "a")
    b = wait(b["id"], {"scanned_a"})
    assert b["error"] == "", b["message"]
    batches.start_scan(b["id"], "b")
    b = wait(b["id"], {"scanned_b"})
    assert b["error"] == "", b["message"]
    # backs came out reversed in the simulation; every page still found its sheet
    ids = sorted(p["sheet_id"] for p in b["pages"])
    assert ids == sorted(batches.expected_ids(b, "a") + batches.expected_ids(b, "b"))
    batches.start_grade(b["id"])
    b = wait(b["id"], {"review", "ready_to_print"})
    assert b["answers"]["total"] == 100
    for item in batches.review_queue():
        batches.decide(item["id"], item["verdict"])
    b = batches.get(b["id"])
    assert b["status"] == "ready_to_print", b["message"]
    batches.start_print(b["id"])
    b = wait(b["id"], {"done"})
    assert b["error"] == "", b["message"]
    job = db.one("SELECT * FROM print_job WHERE batch_id=?", (b["id"],))
    assert job and job["duplex"] == 1
    assert students.get(st["id"])["next_sheet"] == 136
    k = batches.kpis()
    assert k["batches_done"] == 1 and k["sheets_marked"] == 10


def test_grading_matches_truth(station):
    """In simulation the AI reading equals what was written, so verdicts must match the key."""
    import json
    samples.install_samples({"B": range(81, 84)})
    st = students.create("Arjun S.", "B", 81)
    b = batches.create(st["id"], 81, 3, 1)
    batches.start_scan(b["id"], "a")
    wait(b["id"], {"scanned_a"})
    batches.start_grade(b["id"])
    wait(b["id"], {"review", "ready_to_print"})
    rows = db.q("SELECT a.*, p.scan_path, p.sheet_id FROM answer a JOIN page p ON p.id=a.page_id")
    wrong = 0
    for r in rows:
        truth = json.loads(open(r["scan_path"].replace(".png", ".truth.json")).read())
        written = truth["truth"][str(r["question_no"])]
        key = templates.load_key(r["sheet_id"])["answers"][str(r["question_no"])]
        expected = "correct" if written == key else "wrong"
        if r["verdict"] != expected:
            wrong += 1
    assert wrong == 0
