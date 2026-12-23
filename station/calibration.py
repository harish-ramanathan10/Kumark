"""Print alignment calibration.

1. Kumark prints a 2-page (duplex) target sheet: 9 dots + 1 square per side.
2. The tutor feeds that sheet through the document feeder (front pass, then
   back pass, exactly like a worksheet).
3. Kumark finds the dots in the scans and fits an affine map
   print mm -> scan mm for each side.
Marks are then placed with the inverse map, so what is printed lands where
the scanner saw the answer, cancelling both machines' offsets and scale.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import cv2
import numpy as np
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

from . import config, db

PAGE_W, PAGE_H = 215.9, 279.4  # US Letter in mm
DOT_R = 2.5
SQUARE = 8.0
XS = (30.0, PAGE_W / 2, PAGE_W - 30.0)
YS = (40.0, PAGE_H / 2, PAGE_H - 40.0)
DOTS = [(x, y) for y in YS for x in XS]  # row by row, top to bottom
SQUARE_C = (60.0, 22.0)


class CalibrationError(RuntimeError):
    pass


def make_pdf(out: Path) -> Path:
    c = canvas.Canvas(str(out), pagesize=(PAGE_W * mm, PAGE_H * mm))
    try:
        c.setViewerPreference("PrintScaling", "None")
    except Exception:
        pass
    for side in ("FRONT", "BACK"):
        for x, y in DOTS:
            c.circle(x * mm, (PAGE_H - y) * mm, DOT_R * mm, stroke=0, fill=1)
        sx, sy = SQUARE_C
        c.rect((sx - SQUARE / 2) * mm, (PAGE_H - sy - SQUARE / 2) * mm, SQUARE * mm, SQUARE * mm, stroke=0, fill=1)
        c.setFont("Helvetica-Bold", 14)
        c.drawString(75 * mm, (PAGE_H - 25) * mm, f"KUMARK CALIBRATION - {side}")
        c.setFont("Helvetica", 10)
        c.drawString(40 * mm, (PAGE_H - 70) * mm, "1. Put this sheet in the document feeder exactly like a worksheet.")
        c.drawString(40 * mm, (PAGE_H - 77) * mm, "2. Click 'Scan calibration sheet' in Kumark (front pass, then back pass).")
        c.showPage()
    c.save()
    return out


def _find_marks(img: np.ndarray, dpi: int) -> tuple[list[tuple[float, float]], tuple[float, float] | None]:
    px = dpi / 25.4
    _, bw = cv2.threshold(img, 120, 255, cv2.THRESH_BINARY_INV)
    n, _, stats, cents = cv2.connectedComponentsWithStats(bw, 8)
    dot_area = np.pi * (DOT_R * px) ** 2
    sq_area = (SQUARE * px) ** 2
    dots, square = [], None
    for i in range(1, n):
        x, y, w, h, area = stats[i]
        if w == 0 or h == 0:
            continue
        aspect = w / h
        fill = area / (w * h)
        if 0.6 * dot_area < area < 1.5 * dot_area and 0.75 < aspect < 1.33 and 0.65 < fill < 0.9:
            dots.append((cents[i][0] / px, cents[i][1] / px))
        elif 0.6 * sq_area < area < 1.5 * sq_area and 0.75 < aspect < 1.33 and fill > 0.85:
            square = (cents[i][0] / px, cents[i][1] / px)
    return dots, square


def _order(dots: list[tuple[float, float]]) -> list[tuple[float, float]]:
    rows = sorted(dots, key=lambda p: p[1])
    out = []
    for i in range(0, 9, 3):
        out.extend(sorted(rows[i:i + 3], key=lambda p: p[0]))
    return out


def measure(img: np.ndarray, side: str) -> dict:
    dpi = config.get_settings().scan_dpi
    dots, square = _find_marks(img, dpi)
    if len(dots) != 9:
        raise CalibrationError(f"Found {len(dots)} of 9 calibration dots on the {side} side. Rescan the calibration sheet.")
    src = np.array(DOTS, np.float64)
    best = None
    for ordered in (_order(dots), list(reversed(_order(dots)))):  # page may come out upside down
        dst = np.array(ordered, np.float64)
        m, _ = cv2.estimateAffine2D(src, dst, method=cv2.LMEDS)
        if m is None:
            continue
        pred = (m @ np.array([*SQUARE_C, 1.0]))
        sq_err = np.hypot(*(pred - np.array(square))) if square else 0.0
        resid = np.hypot(*(dst - (src @ m[:, :2].T + m[:, 2])).T)
        cand = (sq_err, float(np.sqrt((resid ** 2).mean())), m)
        if best is None or cand[0] < best[0]:
            best = cand
    if best is None:
        raise CalibrationError("Could not fit the calibration.")
    sq_err, rms, m = best
    if square and sq_err > 15:
        raise CalibrationError("Calibration square not where expected. Was the right sheet scanned?")
    db.insert("calibration", {"side": side, "matrix": json.dumps(m.tolist()), "rms_mm": rms, "created_at": time.time()})
    offset = m @ np.array([PAGE_W / 2, PAGE_H / 2, 1.0]) - np.array([PAGE_W / 2, PAGE_H / 2])
    scale = float(np.sqrt(abs(np.linalg.det(m[:, :2]))))
    return {"side": side, "dx_mm": round(float(offset[0]), 2), "dy_mm": round(float(offset[1]), 2), "scale": round(scale, 4), "rms_mm": round(rms, 2)}


def current(side: str) -> np.ndarray:
    row = db.one("SELECT matrix FROM calibration WHERE side=? ORDER BY id DESC LIMIT 1", (side,))
    if not row:
        return np.array([[1.0, 0, 0], [0, 1.0, 0]])
    return np.array(json.loads(row["matrix"]), np.float64)


def summary() -> dict:
    out = {}
    for side in ("a", "b"):
        row = db.one("SELECT * FROM calibration WHERE side=? ORDER BY id DESC LIMIT 1", (side,))
        if not row:
            out[side] = None
            continue
        m = np.array(json.loads(row["matrix"]))
        off = m @ np.array([PAGE_W / 2, PAGE_H / 2, 1.0]) - np.array([PAGE_W / 2, PAGE_H / 2])
        out[side] = {"dx_mm": round(float(off[0]), 2), "dy_mm": round(float(off[1]), 2),
                     "scale": round(float(np.sqrt(abs(np.linalg.det(m[:, :2])))), 4),
                     "rms_mm": round(row["rms_mm"] or 0, 2), "at": row["created_at"]}
    return out


def scan_mm_to_print_mm(pts: np.ndarray, side: str) -> np.ndarray:
    """Inverse of the measured print->scan map."""
    m = current(side)
    a, t = m[:, :2], m[:, 2]
    return (np.linalg.inv(a) @ (np.asarray(pts, np.float64) - t).T).T
