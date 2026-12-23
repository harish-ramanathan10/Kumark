"""Build the PDF of marks that is printed back onto the student's sheets.

Coordinates travel:  template px --(inverse homography)--> this sheet's scan px
                     --(/dpi)--> scan mm --(inverse calibration)--> print mm
so the marks follow where each answer really sat on that physical sheet, and
the calibration cancels the printer's and scanner's own offsets.
"""
from __future__ import annotations

import json
from pathlib import Path

import cv2
import numpy as np
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

from . import calibration, config, pipeline, templates

MM_PER_INCH = 25.4
CHECK_MM = 9.0  # size of the check mark
STROKE_MM = 1.1


def mark_points(page: dict, answers: list[dict]) -> dict:
    """Where to put each mark on this page, in template pixels."""
    t = templates.load(page["sheet_id"])
    checks = []
    by_q = {a["question_no"]: a for a in answers}
    for r in t["regions"]:
        a = by_q.get(r["q"])
        if a and a["verdict"] == "wrong":
            checks.append((r["x"] + r["w"] * 0.82, r["y"] + r["h"] * 0.5))
    sb = t.get("score_box") or {"x": int(t["width_px"] * 0.84), "y": int(t["height_px"] * 0.16)}
    return {"checks": checks, "score": (sb["x"], sb["y"]), "footer": (t["width_px"] * 0.5, t["height_px"] * 0.965)}


def _to_print_mm(page: dict, pts_tpl: list[tuple[float, float]], side: str) -> list[tuple[float, float]]:
    if not pts_tpl:
        return []
    h = np.array(json.loads(page["homography"]), dtype=np.float64)
    dpi = config.get_settings().scan_dpi
    scan_px = pipeline.to_scan_px(h, np.array(pts_tpl, dtype=np.float64))
    scan_mm = scan_px / dpi * MM_PER_INCH
    return [tuple(p) for p in calibration.scan_mm_to_print_mm(scan_mm, side)]


def _page_size_mm(page: dict) -> tuple[float, float]:
    img = cv2.imread(page["scan_path"], cv2.IMREAD_GRAYSCALE)
    dpi = config.get_settings().scan_dpi
    if img is None:
        return 215.9, 279.4
    return img.shape[1] / dpi * MM_PER_INCH, img.shape[0] / dpi * MM_PER_INCH


def _draw_check(c: canvas.Canvas, x_mm: float, y_mm_top: float, page_h_mm: float) -> None:
    s = CHECK_MM
    y = page_h_mm - y_mm_top
    p = c.beginPath()
    p.moveTo((x_mm - s * 0.45) * mm, (y + s * 0.05) * mm)
    p.lineTo((x_mm - s * 0.1) * mm, (y - s * 0.35) * mm)
    p.lineTo((x_mm + s * 0.5) * mm, (y + s * 0.5) * mm)
    c.drawPath(p, stroke=1, fill=0)


def build_pdf(batch: dict, pages: list[dict], answers_by_page: dict[int, list[dict]], out: Path, student_label: str) -> Path:
    """pages must already be in physical stack order, fronts then their backs."""
    s = config.get_settings()
    c = canvas.Canvas(str(out))
    c.setTitle(f"Kumark marks batch {batch['id']}")
    try:
        c.setViewerPreference("PrintScaling", "None")  # a second guard against "fit to page"
    except Exception:  # older reportlab
        pass
    for page in pages:
        if page is None:  # missing back side: keep duplex pairs lined up
            c.setPageSize((215.9 * mm, 279.4 * mm))
            c.showPage()
            continue
        w_mm, h_mm = _page_size_mm(page)
        c.setPageSize((w_mm * mm, h_mm * mm))
        c.setStrokeColorRGB(0, 0, 0)
        c.setFillColorRGB(0, 0, 0)
        c.setLineWidth(STROKE_MM * mm)
        c.setLineCap(1)
        c.setLineJoin(1)
        pts = mark_points(page, answers_by_page.get(page["id"], []))
        side = page["side"]
        for x, y in _to_print_mm(page, pts["checks"], side):
            _draw_check(c, x, y, h_mm)
        if page.get("score") is not None:
            (sx, sy), = _to_print_mm(page, [pts["score"]], side)
            c.circle(sx * mm, (h_mm - sy) * mm, 9 * mm, stroke=1, fill=0)
            c.setFont("Helvetica-Bold", 16)
            c.drawCentredString(sx * mm, (h_mm - sy - 2.2) * mm, str(page["score"]))
        (fx, fy), = _to_print_mm(page, [pts["footer"]], side)
        c.setFont("Helvetica", 6.5)
        c.drawCentredString(fx * mm, (h_mm - fy) * mm, f"KUMARK  {templates.display(page['sheet_id'])}  {student_label}  batch {batch['id']}")
        c.showPage()
    c.save()
    return out


def order_for_print(pages: list[dict], duplex: bool) -> list[dict | None]:
    """Fronts in sheet order, each followed by its back when printing duplex."""
    s = config.get_settings()
    fronts = sorted([p for p in pages if p["side"] == "a" and p["sheet_id"]], key=lambda p: templates.parse_sheet_id(p["sheet_id"])[1])
    backs = {templates.parse_sheet_id(p["sheet_id"])[1]: p for p in pages if p["side"] == "b" and p["sheet_id"]}
    if s.print_stack_order == "reverse":
        fronts.reverse()
    out: list[dict | None] = []
    for f in fronts:
        out.append(f)
        if duplex:
            out.append(backs.get(templates.parse_sheet_id(f["sheet_id"])[1]))
    return out


def preview_png(page: dict, answers: list[dict], with_marks: bool = True, highlight_q: int | None = None) -> bytes:
    """The aligned scan with marks drawn on screen (red), for the web app."""
    scan = pipeline.load_gray(page["scan_path"])
    h = np.array(json.loads(page["homography"]), dtype=np.float64)
    aligned = pipeline.warp(scan, h, page["sheet_id"])
    img = cv2.cvtColor(aligned, cv2.COLOR_GRAY2BGR)
    t = templates.load(page["sheet_id"])
    dpi = t.get("dpi", 300)
    px = dpi / MM_PER_INCH
    red = (56, 67, 207)
    if highlight_q is not None:
        for r in t["regions"]:
            if r["q"] == highlight_q:
                cv2.rectangle(img, (r["x"] - 10, r["y"] - 10), (r["x"] + r["w"] + 10, r["y"] + r["h"] + 10), (66, 100, 201), 8)
    if with_marks:
        pts = mark_points(page, answers)
        s = CHECK_MM * px
        thick = max(2, int(STROKE_MM * px))
        for x, y in pts["checks"]:
            poly = np.array([[x - s * 0.45, y - s * 0.05], [x - s * 0.1, y + s * 0.35], [x + s * 0.5, y - s * 0.5]], np.int32)
            cv2.polylines(img, [poly], False, red, thick, cv2.LINE_AA)
        if page.get("score") is not None:
            sx, sy = map(int, pts["score"])
            cv2.circle(img, (sx, sy), int(9 * px), red, thick, cv2.LINE_AA)
            label = str(page["score"])
            (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 2.2, 6)
            cv2.putText(img, label, (sx - tw // 2, sy + th // 2), cv2.FONT_HERSHEY_SIMPLEX, 2.2, red, 6, cv2.LINE_AA)
    img = cv2.resize(img, None, fx=0.4, fy=0.4, interpolation=cv2.INTER_AREA)
    ok, buf = cv2.imencode(".png", img)
    return buf.tobytes()
