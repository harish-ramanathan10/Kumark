"""Marks land on the answers, and calibration recovers a known printer offset."""
import shutil
import subprocess

import cv2
import numpy as np
import pytest

from station import calibration, config

HAS_PDFTOPPM = shutil.which("pdftoppm") is not None


def raster(pdf, out_prefix, page=1):
    subprocess.run(["pdftoppm", "-r", "300", "-gray", "-f", str(page), "-l", str(page), "-png", str(pdf), str(out_prefix)], check=True)
    files = sorted(out_prefix.parent.glob(out_prefix.name + "*.png"))
    return cv2.imread(str(files[-1]), cv2.IMREAD_GRAYSCALE)


@pytest.mark.skipif(not HAS_PDFTOPPM, reason="needs pdftoppm")
def test_calibration_recovers_offset(station, tmp_path):
    pdf = calibration.make_pdf(tmp_path / "cal.pdf")
    img = raster(pdf, tmp_path / "cal")
    # pretend the printer printed 1.5 mm right, 2.0 mm down and the scanner skewed 0.4 degrees
    px = 300 / 25.4
    h, w = img.shape
    m = cv2.getRotationMatrix2D((w / 2, h / 2), 0.4, 1.0)
    m[0, 2] += 1.5 * px
    m[1, 2] += 2.0 * px
    printed = cv2.warpAffine(img, m, (w, h), borderValue=255)
    r = calibration.measure(printed, "a")
    assert abs(r["dx_mm"] - 1.5) < 0.3 and abs(r["dy_mm"] - 2.0) < 0.3, r
    assert r["rms_mm"] < 0.3
    # a mark meant for scan position S is printed at P such that P lands on S
    target_scan_mm = np.array([[100.0, 150.0]])
    p = calibration.scan_mm_to_print_mm(target_scan_mm, "a")
    landed = (calibration.current("a") @ np.array([*p[0], 1.0]))
    assert np.allclose(landed, target_scan_mm[0], atol=0.05)


def test_calibration_upside_down(station, tmp_path):
    if not HAS_PDFTOPPM:
        pytest.skip("needs pdftoppm")
    pdf = calibration.make_pdf(tmp_path / "cal.pdf")
    img = raster(pdf, tmp_path / "cal")
    r = calibration.measure(cv2.rotate(img, cv2.ROTATE_180), "b")
    assert r["rms_mm"] < 0.3


@pytest.mark.skipif(not HAS_PDFTOPPM, reason="needs pdftoppm")
def test_marks_land_on_answers(station, tmp_path):
    import json, time
    from station import batches, db, samples, students
    samples.install_samples({"C": range(131, 133)})
    st = students.create("Maya P.", "C", 131)
    b = batches.create(st["id"], 131, 2, 1)
    batches.start_scan(b["id"], "a")
    while batches.get(b["id"])["running"] or batches.get(b["id"])["status"] == "scanning":
        time.sleep(0.2)
    # force every answer wrong so every box gets a check mark
    batches.start_grade(b["id"])
    while batches.get(b["id"])["running"] or batches.get(b["id"])["status"] == "grading":
        time.sleep(0.2)
    db.run("UPDATE answer SET verdict='wrong', needs_review=0")
    db.run("UPDATE page SET score=0")
    db.update("batch", b["id"], {"status": "ready_to_print"})
    batches.start_print(b["id"])
    while batches.get(b["id"])["status"] != "done":
        assert not batches.get(b["id"])["error"], batches.get(b["id"])["error"]
        time.sleep(0.2)
    pdf = config.DIRS["prints"] / f"batch_{b['id']}_marks.pdf"
    page = db.q("SELECT * FROM page WHERE batch_id=? ORDER BY sheet_id", (b["id"],))[0]
    marks = raster(pdf, tmp_path / "marks", 1)
    scan = cv2.imread(page["scan_path"], cv2.IMREAD_GRAYSCALE)
    assert abs(marks.shape[0] - scan.shape[0]) < 3 and abs(marks.shape[1] - scan.shape[1]) < 3
    # every check mark should sit inside its answer box as seen in the scan
    from station import pipeline, templates
    t = templates.load(page["sheet_id"])
    H = np.array(json.loads(page["homography"]))
    mark_ink = marks < 128
    for r in t["regions"]:
        corners = np.array([[r["x"], r["y"]], [r["x"] + r["w"], r["y"] + r["h"]]], float)
        (x0, y0), (x1, y1) = pipeline.to_scan_px(H, corners).astype(int)
        box = mark_ink[min(y0, y1):max(y0, y1), min(x0, x1):max(x0, x1)]
        assert box.mean() > 0.002, f"no mark in box Q{r['q']}"
    # save a picture for a human look
    combo = cv2.cvtColor(scan, cv2.COLOR_GRAY2BGR)
    combo[mark_ink[: combo.shape[0], : combo.shape[1]]] = (40, 40, 220)
    cv2.imwrite(str(tmp_path.parent / "marks_check.png"), cv2.resize(combo, None, fx=0.35, fy=0.35))
