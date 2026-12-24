"""Sample completed worksheets (PDF) for trying Kumark without real sheets.

These are Kumark's own generated sheets, laid out like a Kumon worksheet (level and
sheet number, name, date, times and grade box) with questions that fit each level.
They are NOT Kumon material: the questions are generated and no logo is printed. Each PDF
stores what was written in its metadata so the demo grader can mark it
without an AI key. With a Gemini key, the AI grades them from the images
like any other worksheet.
"""
from __future__ import annotations

import io
import json
import random
import re

import cv2
import numpy as np
from PIL import Image
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

DPI = 200
W, H = int(8.5 * DPI), int(11 * DPI)
FONT = cv2.FONT_HERSHEY_SIMPLEX
HAND = cv2.FONT_HERSHEY_SCRIPT_SIMPLEX


# ---------------------------------------------------------------- questions by level
_EARLY = ("7A", "6A", "5A", "4A")


def _frac(a: int, b: int) -> str:
    from math import gcd
    if b < 0:
        a, b = -a, -b
    g = gcd(abs(a), b) or 1
    a, b = a // g, b // g
    return str(a) if b == 1 else f"{a}/{b}"


def _poly(terms: list[tuple[int, int]]) -> str:
    """[(coef, power)] as text such as "2x^2 - 7x - 4"."""
    out = []
    for c, p in terms:
        if c == 0:
            continue
        mag = abs(c)
        body = ("" if mag == 1 and p else str(mag)) + ("x" if p >= 1 else "") + (f"^{p}" if p > 1 else "")
        out.append(("-" if c < 0 else "+", body))
    if not out:
        return "0"
    s = ("-" if out[0][0] == "-" else "") + out[0][1]
    for sign, body in out[1:]:
        s += f" {sign} {body}"
    return s


def _lin(a: int, b: int) -> str:
    """(ax + b) as text."""
    return _poly([(a, 1), (b, 0)])


def _question(level: str, n: int, r: random.Random) -> dict:
    """One question for this level and sheet: what is printed, the right answer and the skill."""
    L = level.upper()
    if L in _EARLY:
        top = {"7A": 10, "6A": 20, "5A": 50, "4A": 120}[L]
        a = r.randint(1, top)
        return {"q": f"{a}, {a + 1}, {a + 2},", "a": str(a + 3), "skill": "Number sequences", "work": f"Each number is one more: {a + 2} + 1 = {a + 3}"}
    if L == "3A":
        a, b = r.randint(1, 20), r.randint(1, 3)
        return {"q": f"{a} + {b} =", "a": str(a + b), "skill": "Adding up to 3", "work": f"Count on {b} from {a}"}
    if L == "2A":
        a, b = r.randint(1, 20), r.randint(4, 10)
        return {"q": f"{a} + {b} =", "a": str(a + b), "skill": "Adding up to 10", "work": f"{a} + {b} = {a + b}"}
    if L == "A":
        if n <= 80:
            a, b = r.randint(10, 40), r.randint(5, 9)
            return {"q": f"{a} + {b} =", "a": str(a + b), "skill": "Addition", "work": f"{a} + {b} = {a + b}"}
        a = r.randint(10, 20); b = r.randint(1, a - 1)
        return {"q": f"{a} - {b} =", "a": str(a - b), "skill": "Subtraction", "work": f"{b} + {a - b} = {a}"}
    if L == "B":
        if n <= 100:
            a, b = r.randint(100, 899), r.randint(10, 99)
            return {"q": f"{a} + {b} =", "a": str(a + b), "skill": "Addition with carrying", "work": f"{a} + {b} = {a + b}"}
        a = r.randint(200, 999); b = r.randint(15, a - 100)
        return {"q": f"{a} - {b} =", "a": str(a - b), "skill": "Subtraction with borrowing", "work": f"{b} + {a - b} = {a}"}
    if L == "D":
        if n <= 100:
            a, b = r.randint(12, 99), r.randint(11, 49)
            return {"q": f"{a} × {b} =", "a": str(a * b), "skill": "Long multiplication", "work": f"{a} × {b} = {a * b}"}
        if n <= 130:
            b, q = r.randint(11, 39), r.randint(2, 9)
            rem = r.randint(0, b - 1)
            ans = f"{q} R{rem}" if rem else str(q)
            return {"q": f"{b * q + rem} ÷ {b} =", "a": ans, "skill": "Long division", "work": f"{b} × {q} = {b * q}" + (f", {rem} left over" if rem else "")}
        d = r.randint(3, 9); a = r.randint(1, d - 1); k = r.randint(2, 6)
        return {"q": f"{a * k}/{d * k} =", "a": _frac(a, d), "skill": "Reducing fractions", "work": f"Divide top and bottom by {k}"}
    if L == "E":
        b, d = r.sample([2, 3, 4, 5, 6, 8, 10], 2)
        a, c = r.randint(1, b - 1), r.randint(1, d - 1)
        if n <= 100:
            return {"q": f"{a}/{b} + {c}/{d} =", "a": _frac(a * d + c * b, b * d), "skill": "Adding fractions", "work": f"Common denominator {b * d}"}
        if a * d < c * b:
            a, b, c, d = c, d, a, b
        return {"q": f"{a}/{b} - {c}/{d} =", "a": _frac(a * d - c * b, b * d), "skill": "Subtracting fractions", "work": f"Common denominator {b * d}"}
    if L == "F":
        if n <= 100:
            b, d = r.randint(2, 9), r.randint(2, 9)
            a, c = r.randint(1, b), r.randint(1, d)
            if r.random() < 0.5:
                return {"q": f"{a}/{b} × {c}/{d} =", "a": _frac(a * c, b * d), "skill": "Multiplying fractions", "work": "Multiply tops and bottoms, then reduce"}
            return {"q": f"{a}/{b} ÷ {c}/{d} =", "a": _frac(a * d, b * c), "skill": "Dividing fractions", "work": "Flip the second fraction and multiply"}
        x, y = r.randint(1, 9), r.randint(1, 9)
        return {"q": f"0.{x} × 0.{y} =", "a": f"{x * y / 100:.2f}".rstrip("0").rstrip("."), "skill": "Multiplying decimals", "work": f"{x} × {y} = {x * y}, two decimal places"}
    if L == "G":
        if n <= 100:
            a, b = r.randint(-12, 12) or 3, r.randint(-12, 12) or -4
            if r.random() < 0.5:
                return {"q": f"({a}) + ({b}) =", "a": str(a + b), "skill": "Adding integers", "work": f"{a} + {b} = {a + b}"}
            return {"q": f"({a}) × ({b}) =", "a": str(a * b), "skill": "Multiplying integers", "work": "Same signs give a positive, different signs a negative"}
        a, x = r.randint(2, 9), r.randint(-6, 9)
        b = r.randint(-15, 15)
        return {"q": f"{_lin(a, b)} = {a * x + b}", "a": f"x = {x}", "skill": "Solving equations", "work": f"{a}x = {a * x}, so x = {x}"}
    if L == "H":
        a, c = r.randint(3, 9), r.randint(1, 2)
        x = r.randint(-5, 9); b = r.randint(-12, 12)
        d = (a - c) * x + b
        return {"q": f"{_lin(a, b)} = {_lin(c, d)}", "a": f"x = {x}", "skill": "Equations with x on both sides", "work": f"{a - c}x = {d - b}"}
    if L in ("I", "J", "K", "L"):
        p = 1 if L == "I" else r.randint(1, 3)
        a, b = r.choice([-1, 1]) * r.randint(1, 7), r.choice([-1, 1]) * r.randint(1, 7)
        exp = _poly([(p, 2), (p * b + a, 1), (a * b, 0)])
        if n <= 100 or L != "I":
            return {"q": f"({_lin(p, a)})({_lin(1, b)}) =", "a": exp, "skill": "Expanding brackets", "work": "Multiply every term by every term"}
        return {"q": f"{exp} =", "a": f"({_lin(1, a)})({_lin(1, b)})", "skill": "Factorising", "work": f"Two numbers that multiply to {a * b} and add to {a + b}"}
    if L in ("M", "N", "O"):
        a, b, c = r.randint(1, 6), r.randint(-9, 9) or 2, r.randint(-9, 9)
        return {"q": f"d/dx ({_poly([(a, 3), (b, 2), (c, 0)])}) =", "a": _poly([(3 * a, 2), (2 * b, 1)]), "skill": "Differentiation", "work": "Bring the power down and reduce it by one"}
    # C and anything unknown
    if n <= 100:
        a, b = r.randint(12, 999), r.randint(2, 9)
        return {"q": f"{a} × {b} =", "a": str(a * b), "skill": "Multiplication", "work": f"{a} × {b} = {a * b}"}
    b, q = r.randint(3, 9), r.randint(2, 9)
    rem = r.randint(0, b - 1) if n > 130 or r.random() < 0.3 else 0
    ans = f"{q} R{rem}" if rem else str(q)
    return {"q": f"{b * q + rem} ÷ {b} =", "a": ans, "skill": "Division with remainders" if rem or n > 130 else "Division",
            "work": f"{b} × {q} = {b * q}" + (f"; {rem} left over" if rem else "")}


TITLES = {"Number sequences": "Write the next number.", "Reducing fractions": "Reduce to lowest terms.",
          "Solving equations": "Solve for x.", "Equations with x on both sides": "Solve for x.", "Expanding brackets": "Expand.",
          "Factorising": "Factorise.", "Differentiation": "Differentiate.", "Division with remainders": "Divide. Write any remainder with R.",
          "Long division": "Divide. Write any remainder with R."}


def _problems(level: str, number: int, side: str) -> list[dict]:
    r = random.Random(f"{level}{number}{side}")
    return [_question(level, number, r) for _ in range(10)]


def _wrong(ans: str, r: random.Random) -> str:
    """A believable slip: one number in the answer off by one, or a remainder left off."""
    if " R" in ans and r.random() < 0.5:
        return ans.split(" R")[0]
    nums = [m for m in re.finditer(r"\d+", ans)]
    if not nums:
        return ans + "1"
    m = r.choice(nums)
    v = int(m.group()) + r.choice([-1, 1, 1])
    return ans[:m.start()] + str(max(0, v)) + ans[m.end():]


# ---------------------------------------------------------------- drawing
def _draw(img, text: str, x: int, y: int, font, scale: float, color, thick: int, measure: bool = False) -> int:
    """Draw maths text with × ÷ signs and ^powers; returns the width."""
    cx = x
    i = 0
    unit = int(26 * scale)
    while i < len(text):
        ch = text[i]
        if ch == "×":
            if not measure:
                s = unit // 2
                cv2.line(img, (cx + 4, y - s - 6), (cx + 4 + s, y - 6), color, thick, cv2.LINE_AA)
                cv2.line(img, (cx + 4, y - 6), (cx + 4 + s, y - s - 6), color, thick, cv2.LINE_AA)
            cx += unit // 2 + 10
        elif ch == "÷":
            if not measure:
                s = unit
                cv2.line(img, (cx, y - s // 2 + 2), (cx + s, y - s // 2 + 2), color, thick, cv2.LINE_AA)
                cv2.circle(img, (cx + s // 2, y - s // 2 - s // 3 + 2), max(2, thick - 1), color, -1, cv2.LINE_AA)
                cv2.circle(img, (cx + s // 2, y - s // 2 + s // 3 + 2), max(2, thick - 1), color, -1, cv2.LINE_AA)
            cx += unit + 6
        elif ch == "^" and i + 1 < len(text):
            sup = text[i + 1]
            (w, _), _ = cv2.getTextSize(sup, font, scale * 0.6, max(1, thick - 1))
            if not measure:
                cv2.putText(img, sup, (cx + 2, y - int(22 * scale)), font, scale * 0.6, color, max(1, thick - 1), cv2.LINE_AA)
            cx += w + 4
            i += 1
        else:
            (w, _), _ = cv2.getTextSize(ch, font, scale, thick)
            if not measure:
                cv2.putText(img, ch, (cx, y), font, scale, color, thick, cv2.LINE_AA)
            cx += w
        i += 1
    return cx - x


def _box(b, x0, y0, x1, y1):
    return [round(y0 / H * 1000), round(x0 / W * 1000), round(y1 / H * 1000), round(x1 / W * 1000)]


def render_page(level: str, number: int, side: str, rng: random.Random, name: str, perfect: bool = False,
                staff_name: str = "", own: str | None = None) -> tuple[np.ndarray, dict]:
    """One side of a worksheet in the usual Kumon layout: level and sheet number in a box at the top
    right, name, date and start and finish times and the grade box on the front, then the questions,
    answered in pencil. The questions fit the level and sheet. No logo or trademark is printed."""
    img = np.full((H, W), 255, np.uint8)
    own = name if own is None else own
    probs = _problems(level, number, side)
    skill = probs[0]["skill"]
    if staff_name:  # an instructor's handwritten name across the top margin
        cv2.putText(img, staff_name, (W // 2 - 220, 72), HAND, 1.9, 35, 4, cv2.LINE_AA)
    cv2.rectangle(img, (90, 90), (W - 90, H - 90), 215, 2)
    # level and sheet number, top right
    label = f"{level} {number} {side}"
    (tw, th), _ = cv2.getTextSize(label, FONT, 1.6, 4)
    lx1 = W - 130
    lx0 = lx1 - tw - 60
    cv2.rectangle(img, (lx0, 120), (lx1, 215), 20, 3)
    cv2.putText(img, label, (lx0 + 30, 168 + th // 2), FONT, 1.6, 20, 4, cv2.LINE_AA)
    cv2.putText(img, skill, (130, 185), FONT, 1.25, 20, 3, cv2.LINE_AA)
    sh, sm = 4, rng.randint(0, 40)
    dur = rng.randint(5, 14)
    start, end = f"{sh}:{sm:02d}", f"{sh + (sm + dur) // 60}:{(sm + dur) % 60:02d}"
    grade_table = []
    if side == "a":
        y = 285
        cv2.putText(img, "Name", (130, y), FONT, 0.85, 110, 2, cv2.LINE_AA)
        cv2.line(img, (225, y + 8), (690, y + 8), 160, 2)
        if own:
            cv2.putText(img, own, (250, y - 6), HAND, 1.4, 60, 3, cv2.LINE_AA)
        cv2.putText(img, "Date", (720, y), FONT, 0.85, 110, 2, cv2.LINE_AA)
        cv2.rectangle(img, (800, y - 50), (950, y + 14), 160, 2)
        cv2.putText(img, f"{rng.randint(1, 12)}/{rng.randint(1, 28)}", (815, y - 4), HAND, 1.3, 60, 3, cv2.LINE_AA)
        cv2.putText(img, "Time", (985, y), FONT, 0.85, 110, 2, cv2.LINE_AA)
        cv2.rectangle(img, (1070, y - 50), (1210, y + 14), 160, 2)
        cv2.putText(img, start, (1082, y - 4), HAND, 1.3, 60, 3, cv2.LINE_AA)
        cv2.putText(img, "~", (1222, y - 10), FONT, 1.0, 110, 2, cv2.LINE_AA)
        cv2.rectangle(img, (1260, y - 50), (1400, y + 14), 160, 2)
        cv2.putText(img, end, (1272, y - 4), HAND, 1.3, 60, 3, cv2.LINE_AA)
        cv2.line(img, (130, 330), (W - 130, 330), 20, 3)
        bands = [("100%", "0", 0, 0, 100), ("~90%", "1~2", 1, 2, 90), ("~80%", "3~4", 3, 4, 80), ("~70%", "5~6", 5, 6, 70), ("69%~", "7~", 7, -1, 69)]
        cw, rh = 112, 46
        gx, gy = W - 130 - cw * len(bands), 350
        cv2.rectangle(img, (gx, gy), (gx + cw * len(bands), gy + 2 * rh), 90, 2)
        cv2.line(img, (gx, gy + rh), (gx + cw * len(bands), gy + rh), 140, 1)
        for i, (lab, mis, lo, hi, pc) in enumerate(bands):
            x0 = gx + i * cw
            if i:
                cv2.line(img, (x0, gy), (x0, gy + 2 * rh), 90, 2)
            (w, _), _ = cv2.getTextSize(lab, FONT, 0.8, 2)
            cv2.putText(img, lab, (x0 + (cw - w) // 2, gy + 32), FONT, 0.8, 20, 2, cv2.LINE_AA)
            (w, _), _ = cv2.getTextSize(mis, FONT, 0.62, 1)
            cv2.putText(img, mis, (x0 + (cw - w) // 2, gy + rh + 31), FONT, 0.62, 90, 1, cv2.LINE_AA)
            grade_table.append({"label": lab, "points": 0, "mistakes_min": lo, "mistakes_max": hi, "percent_min": pc,
                                "box_2d": _box(None, x0, gy, x0 + cw, gy + 2 * rh)})
        iy = 410
    else:
        cv2.line(img, (130, 250), (W - 130, 250), 20, 3)
        iy = 330
    cv2.putText(img, TITLES.get(skill, "Work out each answer."), (130, iy), FONT, 0.9, 90, 2, cv2.LINE_AA)
    # the questions: two columns for short ones, one column for long ones
    qscale = 1.35
    widths = [_draw(img, p["q"], 0, 0, FONT, qscale, 20, 3, measure=True) for p in probs]
    awidths = [_draw(img, p["a"] + "0", 0, 0, HAND, 1.85, 60, 4, measure=True) for p in probs]
    one_col = max(widths) + max(awidths) + 130 > 740
    if one_col:
        probs, widths, awidths = probs[:8], widths[:8], awidths[:8]
    rows = 8 if one_col else 5
    top, step = 590, (175 if one_col else 290)
    questions = []
    for i, p in enumerate(probs):
        col, row = divmod(i, rows)
        x, y = 130 + col * 760, top + row * step
        num = f"({i + 1})"
        cv2.putText(img, num, (x, y), FONT, 0.85, 120, 2, cv2.LINE_AA)
        (lw, lh), lb = cv2.getTextSize(num, FONT, 0.85, 2)
        nbox = _box(None, x - 8, y - lh - 8, x + lw + 8, y + lb + 6)
        _draw(img, p["q"], x + 80, y, FONT, qscale, 20, 3)
        colw = max(widths[col * rows:(col + 1) * rows])
        ax = x + 80 + colw + 50
        room = (W - 130 if one_col else x + 740) - ax
        roll = 1.0 if perfect else rng.random()
        if roll < 0.05:
            written = ""
        elif roll < 0.25:
            written = _wrong(p["a"], rng)
        else:
            written = p["a"]
        if written:
            hs = rng.uniform(1.7, 2.0)
            need = _draw(img, written, 0, 0, HAND, hs, 60, 4, measure=True) + 20
            if need > room:
                hs *= room / need
            _draw(img, written, ax + rng.randint(-4, 12), y + rng.randint(-8, 8), HAND, hs, rng.randint(45, 80), rng.randint(4, 5) if hs > 1.4 else 3)
        box = _box(None, ax - 20, y - 90, ax + room, y + 40)
        questions.append({"number": str(i + 1), "question": p["q"], "student_answer": written,
                          "correct_answer": p["a"], "working": p["work"], "skill": p["skill"], "box_2d": box,
                          "number_box_2d": nbox})
    noise = np.random.default_rng(rng.randint(0, 9999)).normal(0, 3, img.shape)
    img = np.clip(img.astype(np.float32) + noise, 0, 255).astype(np.uint8)
    return img, {"level": level, "sheet_number": number, "side": side, "time_start": start if side == "a" else "",
                 "time_end": end if side == "a" else "", "total_minutes": 0,
                 "topic": skill, "grade_table": grade_table, "questions": questions,
                 "written_name": staff_name, "own_name": own if side == "a" else "", "blank": False, "upside_down": False, "sheet_confidence": 0.97}


def _flip_box(b):
    return [1000 - b[2], 1000 - b[3], 1000 - b[0], 1000 - b[1]] if isinstance(b, list) and len(b) == 4 else b


def upside_down(img: np.ndarray, t: dict) -> tuple[np.ndarray, dict]:
    """The same page turned 180 degrees, with everything read from it moved to match."""
    t = json.loads(json.dumps(t))
    for q in t.get("questions", []):
        q["box_2d"] = _flip_box(q.get("box_2d"))
        q["number_box_2d"] = _flip_box(q.get("number_box_2d"))
    for g in t.get("grade_table", []):
        g["box_2d"] = _flip_box(g.get("box_2d"))
    t["upside_down"] = not t.get("upside_down")
    return np.ascontiguousarray(img[::-1, ::-1]), t


def blank_page(rng: random.Random, note: str = "") -> tuple[np.ndarray, dict]:
    img = np.full((H, W), 255, np.uint8)
    if note:
        cv2.putText(img, note, (200, 400), HAND, 1.6, 70, 3, cv2.LINE_AA)
    noise = np.random.default_rng(rng.randint(0, 9999)).normal(0, 3, img.shape)
    img = np.clip(img.astype(np.float32) + noise, 0, 255).astype(np.uint8)
    return img, {"level": "", "sheet_number": 0, "side": "", "time_start": "", "time_end": "", "total_minutes": 0, "topic": "",
                 "grade_table": [], "questions": [], "written_name": "", "own_name": "", "blank": True, "upside_down": False,
                 "sheet_confidence": 0.0}


def pdf_from(pages: list[tuple[np.ndarray, dict]], title: str) -> bytes:
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=letter)
    truth = {"pages": []}
    for img, t in pages:
        truth["pages"].append(t)
        jb = io.BytesIO()
        Image.fromarray(img).save(jb, format="JPEG", quality=70)
        jb.seek(0)
        c.drawImage(ImageReader(jb), 0, 0, width=letter[0], height=letter[1])
        c.showPage()
    c.setTitle(title)
    c.setSubject("kumark-sample:" + json.dumps(truth, separators=(",", ":")))
    c.save()
    return buf.getvalue()


def stack_sheets(piles: list[dict], seed=0) -> list[tuple[tuple, tuple]]:
    """Physical sheets of a stack, top to bottom, as (up face, down face).

    Each pile: {"name", "write" (the name an instructor writes on the first
    sheet, "" for none), "level", "first", "count", "own" (name on the Name
    line, default the student's name), "upside_down": [sheet numbers],
    "turned": [sheet numbers], "order": [sheet numbers] to shuffle, "blank_after": bool}.
    """
    rng = random.Random(seed)
    out = []
    for pile in piles:
        nums = pile.get("order") or list(range(pile["first"], pile["first"] + pile["count"]))
        for k, n in enumerate(nums):
            write = pile.get("write", "") if k == pile.get("write_on", 0) else ""
            a = render_page(pile["level"], n, "a", rng, pile["name"], perfect=pile.get("perfect", False), staff_name=write, own=pile.get("own"))
            b = render_page(pile["level"], n, "b", rng, pile["name"], perfect=pile.get("perfect", False), own=pile.get("own"))
            if n in pile.get("upside_down", []):
                a, b = upside_down(*a), upside_down(*b)
            up, down = (b, a) if n in pile.get("turned", []) else (a, b)
            out.append((up, down))
        if pile.get("blank_after"):
            out.append((blank_page(rng, "Back on Thursday"), blank_page(rng)))
    return out


def stack_pdfs(piles: list[dict], mode: str = "one_side", second_reversed: bool = True, second_upside_down: bool = False,
               seed=0) -> list[tuple[int, bytes]]:
    """Scanned files for a stack, as the scanner would make them:
    [(pass, pdf)] with pass 1 and 2 for one side per pass, or [(0, pdf)] for both sides."""
    sheets = stack_sheets(piles, seed)
    if mode == "both_sides":
        pages = [f for sh in sheets for f in sh]
        return [(0, pdf_from(pages, "Sample stack"))]
    up = [u for u, _ in sheets]
    down = [d for _, d in sheets]
    if second_reversed:
        down.reverse()
    if second_upside_down:
        down = [upside_down(*d) for d in down]
    return [(1, pdf_from(up, "Sample stack, first pass")), (2, pdf_from(down, "Sample stack, second pass"))]


def stack_parts(piles: list[dict], mode: str = "one_side", second_reversed: bool = True, second_upside_down: bool = False,
                seed=0, per_part: int = 50) -> list[tuple[int, int, bytes]]:
    """Like stack_pdfs, but split into parts of at most `per_part` sheets: [(part, pass, pdf)]."""
    sheets = stack_sheets(piles, seed)
    out = []
    for k in range(0, len(sheets), per_part):
        chunk, part = sheets[k:k + per_part], k // per_part + 1
        if mode == "both_sides":
            out.append((part, 0, pdf_from([f for sh in chunk for f in sh], f"Test stack, part {part}")))
            continue
        up = [u for u, _ in chunk]
        down = [d for _, d in chunk]
        if second_reversed:
            down.reverse()
        if second_upside_down:
            down = [upside_down(*d) for d in down]
        out.append((part, 1, pdf_from(up, f"Test stack, part {part}, first pass")))
        out.append((part, 2, pdf_from(down, f"Test stack, part {part}, second pass")))
    return out


def _short(name: str) -> str:
    t = name.split()
    return f"{t[0]} {t[-1][0]}." if len(t) > 1 else name


def make_pdf(name: str = "Sample Student", level: str = "C", first: int = 131, count: int = 2, seed: int | None = None) -> bytes:
    rng = random.Random(seed if seed is not None else f"{name}{level}{first}")
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=letter)
    truth = {"pages": []}
    for n in range(first, first + count):
        for side in ("a", "b"):
            # the third page of each sample is fully correct, to show the whole-page tick
            img, t = render_page(level, n, side, rng, name, perfect=len(truth["pages"]) == 2)
            truth["pages"].append(t)
            pil = Image.fromarray(img)
            jb = io.BytesIO()
            pil.save(jb, format="JPEG", quality=80)
            jb.seek(0)
            c.drawImage(ImageReader(jb), 0, 0, width=letter[0], height=letter[1])
            c.showPage()
    c.setTitle(f"Sample worksheets {level} {first}-{first + count - 1} ({name})")
    c.setSubject("kumark-sample:" + json.dumps(truth, separators=(",", ":")))
    c.save()
    return buf.getvalue()


# ------------------------------------------------------------------ test stacks
SCRAMBLE = {  # presets: chance (0-100) of each mix-up
    "neat": {"shuffle": 0, "turned": 0, "upside": 0, "blank": 0, "missing": 0, "repeat": 0, "no_name": 0, "name_later": 0,
             "name_forms": 0, "misspell": 0, "own_name": 50},
    "some": {"shuffle": 10, "turned": 5, "upside": 5, "blank": 10, "missing": 5, "repeat": 5, "no_name": 5, "name_later": 5,
             "name_forms": 30, "misspell": 5, "own_name": 50},
    "messy": {"shuffle": 30, "turned": 12, "upside": 12, "blank": 25, "missing": 15, "repeat": 15, "no_name": 15, "name_later": 15,
              "name_forms": 60, "misspell": 15, "own_name": 50},
    "chaos": {"shuffle": 60, "turned": 25, "upside": 25, "blank": 40, "missing": 30, "repeat": 25, "no_name": 30, "name_later": 30,
              "name_forms": 90, "misspell": 30, "own_name": 40},
}


def _misspell(word: str, rng: random.Random) -> str:
    if len(word) < 4:
        return word
    i = rng.randint(1, len(word) - 2)
    return word[:i] + word[i + 1:] if rng.random() < 0.5 else word[:i] + word[i + 1] + word[i] + word[i + 2:]


def written_form(name: str, rng: random.Random, forms: float, misspell: float) -> str:
    """How an instructor might write a student's name on the first sheet."""
    t = name.split()
    first, last = t[0], (t[-1] if len(t) > 1 else "")
    style = "short"
    if last and rng.random() < forms:
        style = rng.choice(["first", "full", "surname_first", "initial", "short"])
    if rng.random() < misspell:
        first = _misspell(first, rng)
    if style == "first" or not last:
        return first
    if style == "full":
        return f"{first} {last}"
    if style == "surname_first":
        return f"{last}, {first}"
    if style == "initial":
        return f"{first[0]}. {last}"
    return f"{first} {last[0]}."


def test_stack(students: list[dict], opts: dict, mode: str = "one_side") -> tuple[list[tuple[int, int, bytes]], dict]:
    """A test stack from real students: [(part, pass, pdf)], plus a summary of what was mixed up.

    opts: count (students in the stack), sheets_min, sheets_max, the mix-up
    chances in SCRAMBLE (0-100), second_reversed, second_upside_down, seed.
    """
    rng = random.Random(opts.get("seed") if opts.get("seed") not in (None, "") else random.randrange(10 ** 9))
    p = {k: max(0, min(100, float(opts.get(k, v)))) / 100 for k, v in SCRAMBLE["some"].items()}
    count = max(1, min(int(opts.get("count") or 4), len(students), 12))
    lo = max(1, min(int(opts.get("sheets_min") or 2), 20))
    hi = max(lo, min(int(opts.get("sheets_max") or 5), 20))
    chosen = rng.sample(students, count)
    piles, notes = [], {"students": [], "mixups": 0}
    for s in chosen:
        # start where the student is up to, after anything already scanned for them
        level = s.get("level") or rng.choice(["3A", "2A", "A", "B", "C", "D", "E", "F", "G", "H", "I"])
        start = int(s.get("next_sheet") or 1) if s.get("level") and s.get("sheet_known", 1) else rng.randint(1, 150)
        n = rng.randint(lo, hi)
        nums = list(range(start, min(start + n, 201)))
        mix = []
        if len(nums) > 2 and rng.random() < p["missing"]:
            nums.pop(rng.randint(1, len(nums) - 2))
            mix.append("missing sheet")
        if len(nums) > 2 and rng.random() < p["shuffle"]:
            rng.shuffle(nums)
            mix.append("shuffled")
        if nums and rng.random() < p["repeat"]:  # one sheet done twice and handed in together
            k = rng.randrange(len(nums))
            nums.insert(k + 1, nums[k])
            mix.append(f"{level} {nums[k]} handed in twice")
        write = "" if rng.random() < p["no_name"] else written_form(s["name"], rng, p["name_forms"], p["misspell"])
        write_on = 1 if (len(nums) > 1 and write and rng.random() < p["name_later"]) else 0
        if not write:
            mix.append("no name")
        elif write_on:
            mix.append("name on second sheet")
        turned = [x for x in nums if rng.random() < p["turned"]]
        upside = [x for x in nums if x not in turned and rng.random() < p["upside"]]
        if turned:
            mix.append(f"{len(turned)} turned over")
        if upside:
            mix.append(f"{len(upside)} upside down")
        blank = rng.random() < p["blank"]
        if blank:
            mix.append("blank page after")
        piles.append({"name": s["name"], "write": write, "write_on": write_on, "level": level, "first": nums[0] if nums else start,
                      "count": len(nums), "order": nums, "own": s["name"] if rng.random() < p["own_name"] else "",
                      "turned": turned, "upside_down": upside, "blank_after": blank, "perfect": rng.random() < 0.15})
        notes["students"].append({"name": s["name"], "sheets": label_range(level, sorted(set(nums))), "written": write or "(none)", "mixups": mix})
        notes["mixups"] += len(mix)
    files = stack_parts(piles, mode, second_reversed=bool(opts.get("second_reversed", True)),
                        second_upside_down=bool(opts.get("second_upside_down", False)), seed=rng.randrange(10 ** 6), per_part=int(opts.get("per_part") or 50))
    notes["sheets"] = sum(pl["count"] + (1 if pl["blank_after"] else 0) for pl in piles)
    return files, notes


def label_range(level: str, nums: list[int]) -> str:
    if not nums:
        return ""
    return f"{level} {min(nums)}" if len(nums) == 1 else f"{level} {min(nums)}\u2013{max(nums)}"
