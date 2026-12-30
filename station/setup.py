"""Printer and scanner setup: one test that checks the whole loop.

1. Kumark makes three test sheets. Staff print them double-sided on blank
   paper. Each face carries a big label, an arrow to the top, two target
   squares and a corner code that Kumark reads without any AI.
2. Staff scan the test sheets exactly as they scan worksheets. Kumark checks
   that every face was found and paired, and learns how this scanner orders
   its second pass.
3. Staff load the sheets (sheet 1 on top, side A facing down, tops toward the
   back of the tray) and print the test marks. Each square should receive its
   own label. One face (2B) gets nothing on purpose: a printer driver that
   skips blank pages pushes every later label one face late.
4. Staff say what they see. Kumark works out whether this printer needs the
   sheets reversed, the faces swapped or a face turned, and any small offset.
"""
from __future__ import annotations

import io
import json
import shutil
from pathlib import Path

import numpy as np

from . import config, corrections, pdfio, sorting

PW, PH = 612.0, 792.0  # US Letter, points
SQ = 54.0  # code squares
MARGIN = 36.0
TARGETS = {1: (306.0, 300.0), 2: (306.0, 540.0)}  # target square centres, points from the top-left
TARGET_SIZE = 170.0
CODES = ["1a", "1b", "2a", "2b", "3a", "3b"]
EMPTY = "2b"  # the face that deliberately gets no test marks


class SetupError(RuntimeError):
    pass


def _dir() -> Path:
    d = config.DATA / "setup"
    d.mkdir(parents=True, exist_ok=True)
    return d


# ------------------------------------------------------------------ test sheets


def test_sheets_pdf() -> bytes:
    from reportlab.pdfgen import canvas
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=(PW, PH))
    c.setTitle("Kumark printer setup sheets")
    c.setAuthor("Kumark")
    for n, code in enumerate(CODES, start=1):
        sheet, side = code[0], code[1].upper()
        c.setFillGray(0)
        c.rect(MARGIN, PH - MARGIN - SQ, SQ, SQ, stroke=0, fill=1)  # orientation square, top left
        for k in range(3):  # three code squares along the bottom: the face number in binary
            x = MARGIN + k * (SQ + 18)
            c.setLineWidth(1)
            c.rect(x, MARGIN, SQ, SQ, stroke=1, fill=1 if (n >> k) & 1 else 0)
        c.setFont("Helvetica-Bold", 44)
        c.drawCentredString(PW / 2, PH - 110, f"SHEET {sheet} \u00b7 SIDE {side}")
        c.setFont("Helvetica", 13)
        c.drawCentredString(PW / 2, PH - 138, "\u2191  Top of the page")
        for t, (x, y) in TARGETS.items():
            yy = PH - y
            c.setLineWidth(1.2)
            c.rect(x - TARGET_SIZE / 2, yy - TARGET_SIZE / 2, TARGET_SIZE, TARGET_SIZE, stroke=1, fill=0)
            c.setLineWidth(0.5)
            c.line(x - TARGET_SIZE / 2, yy, x + TARGET_SIZE / 2, yy)
            c.line(x, yy - TARGET_SIZE / 2, x, yy + TARGET_SIZE / 2)
            c.setFont("Helvetica", 11)
            c.drawCentredString(x, yy - TARGET_SIZE / 2 - 16, "First try" if t == 1 else "Second try")
        c.setFont("Helvetica", 10)
        c.drawCentredString(PW / 2 + 60, MARGIN + 20, "Kumark printer setup. Print double-sided on blank paper.")
        c.showPage()
    c.save()
    return buf.getvalue()


# ------------------------------------------------------------------ reading scans


def _dark(img: np.ndarray, fx: float, fy: float, half: float = 0.018) -> bool:
    h, w = img.shape
    x0, x1 = int((fx - half) * w), int((fx + half) * w)
    y0, y1 = int((fy - half * w / h) * h), int((fy + half * w / h) * h)
    patch = img[max(0, y0):max(1, y1), max(0, x0):max(1, x1)]
    return patch.size > 0 and float(patch.mean()) < 110


def read_code(png: Path) -> tuple[str | None, bool]:
    """(code such as "2a", upside down?) from a scanned test face.

    Finds the solid black squares wherever they are, so it works when the
    scanner adds a margin, scans a longer or wider area than the paper,
    scales slightly or pulls the sheet through a little crooked. Falls back
    to fixed positions for a scan that is exactly the page."""
    from PIL import Image
    with Image.open(png) as im:
        img = np.asarray(im.convert("L"), dtype=np.uint8)
    found = _code_from_squares(img)
    return found if found[0] else _code_fixed(img)


def _code_fixed(img: np.ndarray) -> tuple[str | None, bool]:
    ox, oy = (MARGIN + SQ / 2) / PW, (MARGIN + SQ / 2) / PH
    tl, br = _dark(img, ox, oy), _dark(img, 1 - ox, 1 - oy)
    if tl == br:
        return None, False
    upside = br
    n = 0
    for k in range(3):
        fx = (MARGIN + k * (SQ + 18) + SQ / 2) / PW
        fy = 1 - (MARGIN + SQ / 2) / PH
        if upside:
            fx, fy = 1 - fx, 1 - fy
        if _dark(img, fx, fy, 0.012):
            n |= 1 << k
    return (CODES[n - 1] if 1 <= n <= 6 else None), upside


def _filled_squares(img: np.ndarray) -> list[dict]:
    """Solid dark squares of about the size of the code squares (at 100 dpi, 75 px)."""
    import cv2
    t, _ = cv2.threshold(img, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    dark = (img < min(int(t), 150)).astype(np.uint8)
    n, lab, stats, cents = cv2.connectedComponentsWithStats(dark, 8)
    side_px = SQ * 100 / 72
    out = []
    for k in range(1, n):
        x, y, w, h, area = stats[k]
        if area < (side_px * 0.55) ** 2 or area > (side_px * 1.6) ** 2:
            continue
        pts = np.column_stack(np.nonzero(lab[y:y + h, x:x + w] == k))[:, ::-1].astype(np.float32)
        (cx, cy), (rw, rh), ang = cv2.minAreaRect(pts)
        if min(rw, rh) < 1 or not 0.8 <= rw / rh <= 1.25 or area < 0.85 * rw * rh:
            continue  # not square, or not solid (letters, outlines, the target squares)
        out.append({"x": x + cx, "y": y + cy, "side": (rw + rh) / 2, "angle": ((ang + 45) % 90) - 45})
    return out


def _code_from_squares(img: np.ndarray) -> tuple[str | None, bool]:
    sq = _filled_squares(img)
    if len(sq) < 2 or len(sq) > 6:
        return None, False
    unit = float(np.median([q["side"] for q in sq])) / SQ  # pixels per point, from the squares themselves
    tilt = np.deg2rad(float(np.median([q["angle"] for q in sq])))
    c, s_ = np.cos(-tilt), np.sin(-tilt)
    rows_apart = (PH - 2 * MARGIN - SQ) * unit  # orientation square to the code row
    step = (SQ + 18) * unit  # code square to code square
    width = img.shape[1]
    best = []
    for o in sq:
        for upside in (False, True):
            sign = -1 if upside else 1
            n, ok = 0, True
            for q in sq:
                if q is o:
                    continue
                dx, dy = q["x"] - o["x"], q["y"] - o["y"]
                dx, dy = dx * c - dy * s_, dx * s_ + dy * c  # undo the tilt
                k = round(sign * dx / step)
                if abs(sign * dy - rows_apart) > 0.12 * rows_apart or k not in (0, 1, 2) or abs(sign * dx - k * step) > 0.3 * step:
                    ok = False
                    break
                n |= 1 << k
            if ok and 1 <= n <= 6:
                best.append((o, upside, n))
    if not best:
        return None, False
    if len(best) > 1:  # one code square only: the orientation square sits at the left upright, at the right upside down
        best = [b for b in best if (b[0]["x"] < width / 2) != b[1]] or best[:1]
    o, upside, n = best[0]
    return CODES[n - 1], upside


def save_scan(pass_no: int, pdf: bytes) -> dict:
    if pass_no not in (0, 1, 2):
        raise SetupError("Unknown scan pass")
    if not pdf[:1024].lstrip().startswith(b"%PDF"):
        raise SetupError("That file isn't a PDF.")
    d = _dir()
    if pass_no == 0:
        for p in (1, 2):
            (d / f"scan_{p}.pdf").unlink(missing_ok=True)
    else:
        (d / "scan_0.pdf").unlink(missing_ok=True)
    (d / f"scan_{pass_no}.pdf").write_bytes(pdf)
    return {"ok": True}


def check() -> dict:
    """Read the scanned test sheets and pair their faces like a real stack."""
    s = config.get_settings()
    d = _dir()
    work = d / "pages"
    shutil.rmtree(work, ignore_errors=True)
    files = {p: d / f"scan_{p}.pdf" for p in (0, 1, 2) if (d / f"scan_{p}.pdf").exists()}
    if s.scanner_mode == "one_side" and 0 not in files and not (1 in files and 2 in files):
        raise SetupError("Add both passes of the test sheets: the first pass, then the turned-over stack.")
    if not files:
        raise SetupError("Add the scan of the test sheets first.")

    def faces_of(path: Path, tag: str) -> list[dict]:
        out = []
        for i, (png, w, h, wpt, hpt) in enumerate(pdfio.rasterize(path, work, 100, 20, prefix=tag)):
            code, upside = read_code(png)
            out.append({"id": f"{tag}{i}", "img": png.name, "code": code, "upside_down": upside, "width_pt": wpt, "height_pt": hpt,
                        "level": "T" if code else "", "sheet_number": int(code[0]) if code else None, "side": code[1] if code else "",
                        "blank": code is None})
        return out

    if 0 in files:
        pages = faces_of(files[0], "s0_")
        if len(pages) % 2:
            raise SetupError(f"The scan has {len(pages)} pages, an odd number. Turn off the scanner's skip-blank-pages option and scan again.")
        if s.scanner_mode == "both_sides":
            up, down = pages[0::2], pages[1::2]
        else:
            up, down = pages[:len(pages) // 2], pages[len(pages) // 2:]
    else:
        up, down = faces_of(files[1], "s1_"), faces_of(files[2], "s2_")
    if len(up) != len(down):
        raise SetupError(f"The first pass has {len(up)} pages and the second has {len(down)}. Scan both passes again.")
    reversed_ = False
    if s.scanner_mode == "one_side":
        pr = sorting.pair_passes(up, down, s.scan_second_pass_reversed)
        reversed_ = pr["reversed"]
        if reversed_:
            down = list(reversed(down))
    for group in (up, down):  # a whole pass upside down is turned upright, as for real stacks
        if group and sum(1 for p in group if p["upside_down"]) * 2 > len(group):
            for p in group:
                p["upside_down"] = not p["upside_down"]
    sheets = [{"idx": i, "up": u, "down": dn} for i, (u, dn) in enumerate(zip(up, down))]
    codes = [f["code"] for sh in sheets for f in (sh["up"], sh["down"])]
    problems = []
    if sorted(c for c in codes if c) != sorted(CODES):
        missing = [c.upper() for c in CODES if c not in codes]
        problems.append("Kumark couldn't find " + ", ".join(f"sheet {m[0]} side {m[1]}" for m in missing) + "." if missing
                        else "Some faces appear twice.")
    for sh in sheets:
        a, b = sh["up"]["code"], sh["down"]["code"]
        if a and b and a[0] != b[0]:
            problems.append(f"The faces of one sheet don't match ({a.upper()} with {b.upper()}). Check that both passes are of the same stack.")
            break
    result = {"ok": not problems, "problems": problems, "second_pass_reversed": reversed_ if s.scanner_mode == "one_side" else None,
              "sheets": [{"up": sh["up"]["code"], "down": sh["down"]["code"], "up_upside_down": sh["up"]["upside_down"],
                          "down_upside_down": sh["down"]["upside_down"], "up_img": sh["up"]["img"], "down_img": sh["down"]["img"]}
                         for sh in sheets]}
    (d / "scan.json").write_text(json.dumps({"sheets": sheets, "result": result}), encoding="utf-8")
    if result["ok"] and s.scanner_mode == "one_side":
        config.update_settings({"scan_second_pass_reversed": reversed_})
    return result


def confirm() -> dict:
    """Staff looked at the scanned pages and they are in order (sheet 1 front and back,
    then sheet 2, then sheet 3), though Kumark couldn't read the codes: go on with the
    order the scanning type in Settings gives."""
    path = _dir() / "scan.json"
    if not path.exists():
        raise SetupError("Scan the test sheets first.")
    data = json.loads(path.read_text(encoding="utf-8"))
    sheets = data["sheets"]
    if len(sheets) != 3:
        raise SetupError(f"The scan has {len(sheets)} sheets, not 3. Scan the three test sheets again.")
    for i, sh in enumerate(sheets):
        for f, side in ((sh["up"], "a"), (sh["down"], "b")):
            if not f.get("code"):
                f.update({"code": f"{i + 1}{side}", "upside_down": False, "level": "T", "sheet_number": i + 1, "side": side, "blank": False})
    res = data["result"]
    res.update({"ok": True, "problems": [], "confirmed": True,
                "sheets": [{**r, "up": sh["up"]["code"], "down": sh["down"]["code"]} for r, sh in zip(res["sheets"], sheets)]})
    path.write_text(json.dumps({"sheets": sheets, "result": res}), encoding="utf-8")
    return res


def page_image(name: str) -> Path:
    import re
    if not re.fullmatch(r"s[012]_[\w.-]+\.png", name):
        raise SetupError("Not found")
    p = _dir() / "pages" / name
    if not p.exists():
        raise SetupError("Scan the test sheets again.")
    return p


# ------------------------------------------------------------------ test marks


def _marks_for(code: str, upside: bool, attempt: int) -> list[dict]:
    if code == EMPTY or not code:
        return []
    x, y = TARGETS[attempt]
    fx, fy = x / PW, y / PH
    marks = [{"kind": "label", "text": code.upper(), "x": fx, "y": fy, "size": 0.09, "rot": 0},
             {"kind": "crosshair", "x": fx, "y": fy, "size": TARGET_SIZE * 0.8 / PW, "rot": 0}]
    return corrections.turned(marks) if upside else marks


def overlay(attempt: int = 1) -> list[tuple[str, Path]]:
    s = config.get_settings()
    path = _dir() / "scan.json"
    if not path.exists():
        raise SetupError("Scan the test sheets first.")
    data = json.loads(path.read_text(encoding="utf-8"))
    if not data["result"]["ok"]:
        raise SetupError("Fix the scan of the test sheets first.")
    sheets = []
    for sh in data["sheets"]:
        u, dn = sh["up"], sh["down"]
        sheets.append({"idx": sh["idx"], "up": u, "down": dn,
                       "up_marks": _marks_for(u["code"], u["upside_down"], attempt),
                       "down_marks": _marks_for(dn["code"], dn["upside_down"], attempt)})
    # the test is loaded the standard way: sheet 1 on top, side A facing down
    first = sheets[0]
    top = "first" if (first["up"]["code"] or "")[:1] == "1" else "last"
    one = next(sh for sh in sheets if (sh["up"]["code"] or "")[:1] == "1")
    face = "down" if one["up"]["code"] == "1a" else "up"
    plan = corrections.plan_print(sheets, top, face, s)
    # what these test marks were printed with: the answer about them corrects this, not whatever was saved since
    (_dir() / f"printed_try{attempt}.json").write_text(json.dumps({k: getattr(s, k) for k in _PRINT_KEYS}), encoding="utf-8")
    return corrections.build_print(plan, _dir(), f"test_marks_try{attempt}", s)


_PRINT_KEYS = ("print_reverse", "print_swap_faces", "print_rotate_first", "print_rotate_second", "print_simplex_second_reverse",
               "offset_first_x_mm", "offset_first_y_mm", "offset_second_x_mm", "offset_second_y_mm")


def _printed_with(attempt: int) -> dict:
    s = config.get_settings()
    base = {k: getattr(s, k) for k in _PRINT_KEYS}
    try:
        base.update(json.loads((_dir() / f"printed_try{attempt}.json").read_text(encoding="utf-8")))
    except (OSError, ValueError):
        pass
    return base


def answer(data: dict) -> dict:
    """Adjust the printer settings from what staff saw on the test sheets.

    q1: the label seen in the square on sheet 1, side A ("1a", "1b", "3a",
    "3b" or "none"); q1_upside: it was upside down. q2/q2_upside: the same
    for sheet 1, side B. q3: the label seen on sheet 3, side A. a_x, a_y, b_x,
    b_y: the mark shift for side A and side B in mm (right and down positive),
    as staff set it; the form starts from the shift this print used.
    """
    s = config.get_settings()
    # corrections are worked out from the settings that print used, so saving the same answer twice changes nothing
    base = _printed_with(2 if str(data.get("attempt")) == "2" else 1)
    q1, q2, q3 = (str(data.get(k) or "").lower() for k in ("q1", "q2", "q3"))
    up1, up2 = bool(data.get("q1_upside")), bool(data.get("q2_upside"))
    ch: dict = {}
    advice = []
    valid = ("1a", "1b", "3a", "3b")
    if q1 not in valid:
        return {"ok": False, "advice": ["If side A of sheet 1 has no label, check that the sheets were loaded with sheet 1 on top "
                                        "and side A facing down, then print the test marks again."], "settings": config.public_settings()}
    reverse, swap = base["print_reverse"], base["print_swap_faces"]
    if q1[0] == "3":
        reverse = not reverse
    if q1[1] == "b":
        swap = not swap
    rot = {"first": base["print_rotate_first"], "second": base["print_rotate_second"]}
    simplex_rev = base["print_simplex_second_reverse"]

    def slot_now(code: str) -> str:  # which slot held this face's marks in the print just made
        return "first" if (code[1] == "a") != base["print_swap_faces"] else "second"
    if up1:
        rot[slot_now(q1)] = not rot[slot_now(q1)]
    if q2 in valid:
        if s.print_mode == "simplex" and q2[0] != q1[0]:
            simplex_rev = not simplex_rev
        if up2:
            rot[slot_now(q2)] = not rot[slot_now(q2)]
    rot_first, rot_second = rot["first"], rot["second"]
    ch.update(print_reverse=reverse, print_swap_faces=swap, print_rotate_first=rot_first, print_rotate_second=rot_second,
              print_simplex_second_reverse=simplex_rev)
    good = q1 == "1a" and not up1 and q2 == "1b" and not up2
    if good and q3 and q3 != "3a":
        advice.append("Sheets 1 came out right but sheet 3 didn't: the printer is skipping pages with nothing on them. "
                      "Turn off Skip Blank Page in the printer settings on this computer, then print the test marks again.")
    # the mark shift for each side, as typed (prefilled with what this print used); blank keeps that value
    def was(side: str, axis: str) -> float:
        slot = ("second" if base["print_swap_faces"] else "first") if side == "a" else ("first" if base["print_swap_faces"] else "second")
        return float(base[f"offset_{slot}_{axis}_mm"])
    changed = False
    for side in ("a", "b"):
        slot = ("second" if swap else "first") if side == "a" else ("first" if swap else "second")
        for axis in ("x", "y"):
            v = data.get(f"{side}_{axis}")
            try:
                v = was(side, axis) if v in (None, "") else max(-20.0, min(20.0, round(float(v), 1)))
            except (TypeError, ValueError):
                v = was(side, axis)
            changed = changed or abs(v - was(side, axis)) > 1e-9
            ch[f"offset_{slot}_{axis}_mm"] = v
    done = good and not advice
    if done:
        ch["setup_done"] = True
        if changed:
            advice.append("Shift saved. Print the second try to check it.")
    elif not advice:
        advice.append("Settings adjusted. Print the test marks again into the second-try squares to confirm.")
    config.update_settings(ch)
    return {"ok": True, "done": done, "recheck": done and changed, "advice": advice, "settings": config.public_settings()}


def simulated_scan(mode: str, second_reversed: bool = True, turn: set | None = None) -> list[tuple[int, bytes]]:
    """Scans of the test sheets as a scanner would make them (for demo mode and tests)."""
    import pypdfium2 as pdfium
    from PIL import Image
    from reportlab.lib.utils import ImageReader
    from reportlab.pdfgen import canvas
    pdf = pdfium.PdfDocument(test_sheets_pdf())
    imgs = [pdf[i].render(scale=100 / 72).to_pil().convert("L") for i in range(len(pdf))]
    turn = turn or set()
    imgs = [im.rotate(180) if CODES[i] in turn else im for i, im in enumerate(imgs)]

    def mk(pages):
        buf = io.BytesIO()
        c = canvas.Canvas(buf, pagesize=(PW, PH))
        for im in pages:
            b = io.BytesIO()
            im.save(b, format="PNG")
            b.seek(0)
            c.drawImage(ImageReader(b), 0, 0, width=PW, height=PH)
            c.showPage()
        c.save()
        return buf.getvalue()
    if mode == "both_sides":
        return [(0, mk(imgs))]
    up, down = imgs[0::2], imgs[1::2]
    if second_reversed:
        down = down[::-1]
    return [(1, mk(up)), (2, mk(down))]
