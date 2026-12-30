"""The corrections PDF: only the marks to print on top of the original worksheet.

Every page is exactly the size of the matching page of the uploaded PDF and
holds nothing but the correction symbols, so feeding the student's own
worksheets back into the printer prints the marks right on them.

Rules (the same rules draw the preview in the app):
- A page where every question is fully correct gets one large tick across the
  page, and no other marks.
- Otherwise each question gets a symbol directly over its printed number:
  a cross for 0, a triangle for half marks, and a tick for full marks only
  when "Mark correct questions" is on in Settings (off by default).
- On the front page of each sheet, the grade that matches the sheet's number
  of mistakes is circled in the printed grade box.
"""
from __future__ import annotations

from pathlib import Path

from . import config

RED = (0.898, 0.251, 0.165)  # #E5402A
TICK = [(-0.42, 0.02), (-0.12, 0.34), (0.46, -0.40)]
CROSS = [[(-0.34, -0.34), (0.34, 0.34)], [(0.34, -0.34), (-0.34, 0.34)]]
TRIANGLE = [(0.0, -0.40), (0.42, 0.33), (-0.42, 0.33)]


def page_marks(page: dict, overlay_correct: bool | None = None) -> list[dict]:
    """The marks for one page, in page fractions.

    Each mark is {"kind": "tick"|"cross"|"triangle"|"page_tick", "x": centre 0-1,
    "y": centre 0-1, "size": width of the symbol as a fraction of page width,
    "question_id": id or None}, or {"kind": "circle", "x", "y", "w", "h"} (all
    page fractions) around the sheet's grade. Positions are on the page as it
    was scanned; "rot": 180 means the sheet sits upside down in the stack, so
    the symbols are drawn upside down too and read correctly on the paper.
    """
    if overlay_correct is None:
        overlay_correct = config.get_settings().overlay_correct
    rot = 180 if page.get("upside_down") else 0
    return [{**m, "rot": rot} for m in _marks(page, overlay_correct)]


def _marks(page: dict, overlay_correct: bool) -> list[dict]:
    out = []
    gb = page.get("grade_circle") or []
    if len(gb) == 4:
        y0, x0, y1, x1 = (v / 1000 for v in gb)
        out.append({"kind": "circle", "x": (x0 + x1) / 2, "y": (y0 + y1) / 2, "w": (x1 - x0) * 1.12, "h": (y1 - y0) * 1.22,
                    "question_id": None})
    qs = page.get("questions") or []
    if not qs:
        return out
    w = float(page.get("width_pt") or page.get("width") or 612)
    h = float(page.get("height_pt") or page.get("height") or 792)
    if all(q["mark"] >= 1 for q in qs):
        return out + [{"kind": "page_tick", "x": 0.5, "y": 0.5, "size": 0.5, "question_id": None}]
    for q in qs:
        kind = "tick" if q["mark"] >= 1 else "triangle" if q["mark"] > 0 else "cross"
        if kind == "tick" and not overlay_correct:
            continue
        x, y, size = _anchor(q, w, h)
        if x is None:
            continue
        out.append({"kind": kind, "x": x, "y": y, "size": size, "question_id": q.get("id")})
    return out


def _anchor(q: dict, w: float, h: float) -> tuple[float | None, float, float]:
    """Centre of the printed question number and a symbol size that covers it."""
    nb = q.get("number_box") or []
    if len(nb) == 4:
        y0, x0, y1, x1 = (v / 1000 for v in nb)
        box_w_pt, box_h_pt = (x1 - x0) * w, (y1 - y0) * h
        size_pt = max(min(max(box_w_pt * 1.25, box_h_pt * 2.2), 46.0), 20.0)
        return (x0 + x1) / 2, (y0 + y1) / 2, size_pt / w
    b = q.get("box") or []
    if len(b) == 4:  # no number found: mark just left of the answer
        y0, x0, y1, x1 = (v / 1000 for v in b)
        size_pt = 26.0
        return max(x0 - 0.5 * size_pt / w, 0.5 * size_pt / w), (y0 + y1) / 2, size_pt / w
    return None, 0.0, 0.0


def page_size_pt(page: dict) -> tuple[float, float]:
    if page.get("width_pt") and page.get("height_pt"):
        return float(page["width_pt"]), float(page["height_pt"])
    dpi = config.get_settings().page_dpi or 150
    return float(page.get("width") or 1275) * 72 / dpi, float(page.get("height") or 1650) * 72 / dpi


def turned(marks: list[dict]) -> list[dict]:
    """The same marks with the whole page turned 180 degrees."""
    out = []
    for m in marks:
        n = {**m, "x": 1 - m["x"], "y": 1 - m["y"], "rot": (m.get("rot", 0) + 180) % 360}
        out.append(n)
    return out


def plan_print(sheets: list[dict], top: str, face: str, s) -> list[dict]:
    """The print pages, in the order the printer takes them.

    `sheets` are physical sheets in scan order: {"idx", "up", "down",
    "up_marks", "down_marks"}. `top` says which end of the stack is on top in
    the tray ("first" or "last" sheet of the scan) and `face` whether the side
    that was up when scanned now faces "down" (the usual way) or "up".
    The printer's own habits, learned by the setup test, come from settings.

    Each sheet gives two pages, its first and second slot. Returns
    [{"sheet", "slot": "first"|"second", "face": "up"|"down", "page", "marks", "rotate"}].
    """
    if getattr(s, "print_mode", "") == "simplex":
        return _plan_one_side(sheets)
    order = list(sheets) if top == "first" else list(reversed(sheets))
    if s.print_reverse:
        order.reverse()
    first_face = "up" if face == "down" else "down"
    if s.print_swap_faces:
        first_face = "down" if first_face == "up" else "up"
    second_face = "down" if first_face == "up" else "up"
    out = []
    for sh in order:
        for slot, fc, rotate in (("first", first_face, s.print_rotate_first), ("second", second_face, s.print_rotate_second)):
            page = sh.get(fc)
            marks = list(sh.get(f"{fc}_marks") or [])
            out.append({"sheet": sh["idx"], "slot": slot, "face": fc, "page": page, "marks": turned(marks) if rotate else marks, "rotate": rotate})
    return out


def _plan_one_side(sheets: list[dict]) -> list[dict]:
    """One side at a time on the Brother MFC-L2740DW, with the stack loaded side A up, top sheet first.
    The printer prints on the side facing down, so the first run marks every side B in stack order. Its
    face-down output tray stacks them last sheet on top; turning that pile over (side to side, like a
    page) puts side A down with the first sheet on top again, so the second run marks every side A in
    the same order. Each sheet's side A is found from what was read on it, so a sheet that went through
    the scanner turned over still gets the right marks on each side."""
    out = []
    for sh in sheets:
        up_side = str((sh.get("up") or {}).get("side") or "")
        down_side = str((sh.get("down") or {}).get("side") or "")
        a_face = "down" if down_side == "a" and up_side != "a" else "up"
        b_face = "down" if a_face == "up" else "up"
        for slot, fc in (("first", b_face), ("second", a_face)):
            out.append({"sheet": sh["idx"], "slot": slot, "face": fc, "page": sh.get(fc),
                        "marks": list(sh.get(f"{fc}_marks") or []), "rotate": False})
    return out


MM = 72 / 25.4


def build_print(plan: list[dict], out_dir: Path, name: str, s) -> list[tuple[str, Path]]:
    """Write the print file(s): one double-sided file, or with one side at a
    time a file for the first slots and a file for the second slots."""
    from reportlab.pdfgen import canvas

    def write(pages: list[dict], path: Path, title: str) -> Path:
        tmp = path.with_suffix(".tmp")
        w0, h0 = page_size_pt(pages[0]["page"] or {})
        c = canvas.Canvas(str(tmp), pagesize=(w0, h0), pageCompression=1)
        c.setTitle(title)
        c.setAuthor("Kumark")
        c.setCreator("Kumark")
        for pg in pages:
            w, h = page_size_pt(pg["page"] or {})
            c.setPageSize((w, h))
            ox = (s.offset_first_x_mm if pg["slot"] == "first" else s.offset_second_x_mm) * MM
            oy = (s.offset_first_y_mm if pg["slot"] == "first" else s.offset_second_y_mm) * MM
            for m in pg["marks"]:
                _draw(c, m, w, h, ox, oy)
            c.showPage()
        c.save()
        tmp.replace(path)
        return path

    if s.print_mode == "simplex":
        firsts = [p for p in plan if p["slot"] == "first"]
        seconds = [p for p in plan if p["slot"] == "second"]  # the turned-over pile is back in stack order
        return [("first", write(firsts, out_dir / f"{name}_first.pdf", "Corrections, first side")),
                ("second", write(seconds, out_dir / f"{name}_second.pdf", "Corrections, second side"))]
    return [("both", write(plan, out_dir / f"{name}.pdf", "Corrections, double-sided"))]


def build(sub: dict) -> Path:
    from reportlab.pdfgen import canvas

    out = config.dirs()["corrections"] / f"corrections_{sub['id']}.pdf"
    tmp = out.with_suffix(".tmp")
    overlay_correct = config.get_settings().overlay_correct
    pages = sub.get("pages") or []
    first = page_size_pt(pages[0]) if pages else (612.0, 792.0)
    c = canvas.Canvas(str(tmp), pagesize=first, pageCompression=1)
    c.setTitle(f"Corrections overlay · {sub.get('student_name', '')}")
    c.setAuthor("Kumark")
    c.setCreator("Kumark")
    for page in pages:
        w, h = page_size_pt(page)
        c.setPageSize((w, h))
        for m in page_marks(page, overlay_correct):
            _draw(c, m, w, h)
        c.showPage()
    if not pages:
        c.showPage()
    c.save()
    tmp.replace(out)
    return out


def _draw(c, m: dict, w: float, h: float, ox: float = 0.0, oy: float = 0.0) -> None:
    # PDF origin is bottom-left; offsets are right and down on the printed page
    cx, cy = m["x"] * w + ox, (1 - m["y"]) * h - oy
    if m["kind"] == "label":  # setup test only
        c.saveState()
        c.setFillColorRGB(*RED)
        c.translate(cx, cy)
        if m.get("rot", 0) == 180:
            c.rotate(180)
        size = m["size"] * w
        c.setFont("Helvetica-Bold", size)
        c.drawCentredString(0, -size * 0.35, m["text"])
        c.restoreState()
        return
    if m["kind"] == "crosshair":  # setup test only
        half = m["size"] * w / 2
        c.setStrokeColorRGB(*RED)
        c.setLineWidth(1.2)
        c.line(cx - half, cy, cx - half * 0.45, cy)
        c.line(cx + half * 0.45, cy, cx + half, cy)
        c.line(cx, cy - half, cx, cy - half * 0.45)
        c.line(cx, cy + half * 0.45, cx, cy + half)
        return
    if m["kind"] == "circle":
        rw, rh = m["w"] * w / 2, m["h"] * h / 2
        c.setStrokeColorRGB(*RED)
        c.setLineWidth(max(min(rw, rh) * 0.12, 2.2))
        c.ellipse(cx - rw, cy - rh, cx + rw, cy + rh, stroke=1, fill=0)
        return
    s = m["size"] * w
    k = -1 if m.get("rot", 0) == 180 else 1
    c.setStrokeColorRGB(*RED)
    c.setLineCap(1)
    c.setLineJoin(1)

    def pt(p):
        return cx + k * p[0] * s, cy - k * p[1] * s

    if m["kind"] in ("tick", "page_tick"):
        c.setLineWidth(max(s * (0.045 if m["kind"] == "page_tick" else 0.11), 2.2))
        path = c.beginPath()
        path.moveTo(*pt(TICK[0]))
        for p in TICK[1:]:
            path.lineTo(*pt(p))
        c.drawPath(path, stroke=1, fill=0)
    elif m["kind"] == "cross":
        c.setLineWidth(max(s * 0.11, 2.2))
        for a, b in CROSS:
            c.line(*pt(a), *pt(b))
    elif m["kind"] == "triangle":
        c.setLineWidth(max(s * 0.10, 2.0))
        path = c.beginPath()
        path.moveTo(*pt(TRIANGLE[0]))
        for p in TRIANGLE[1:]:
            path.lineTo(*pt(p))
        path.close()
        c.drawPath(path, stroke=1, fill=0)
