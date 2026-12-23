"""Sample completed worksheets (PDF) for trying Kumark without real sheets.

These are Kumark's own simple division sheets, NOT Kumon material. Each PDF
stores what was written in its metadata so the demo grader can mark it
without an AI key. With a Gemini key, the AI grades them from the images
like any other worksheet.
"""
from __future__ import annotations

import io
import json
import random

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


def _problems(level: str, number: int, side: str) -> list[dict]:
    rng = random.Random(f"{level}{number}{side}")
    out = []
    for _ in range(10):
        b = rng.randint(3, 9)
        q = rng.randint(2, 9)
        r = rng.randint(0, b - 1) if rng.random() < 0.8 else 0
        n = b * q + r
        ans = f"{q} R{r}" if r else str(q)
        work = f"{b} x {q} = {b * q}" + (f"; {n} - {b * q} = {r} left over" if r else ", nothing left over")
        out.append({"n": n, "b": b, "answer": ans, "working": work, "has_rem": r > 0})
    return out


def _div_sign(img, x, y, size, color, thick):
    cv2.line(img, (x, y - size // 3), (x + size, y - size // 3), color, thick, cv2.LINE_AA)
    cv2.circle(img, (x + size // 2, y - size // 3 - size // 3), max(3, thick), color, -1, cv2.LINE_AA)
    cv2.circle(img, (x + size // 2, y - size // 3 + size // 3), max(3, thick), color, -1, cv2.LINE_AA)


def render_page(level: str, number: int, side: str, rng: random.Random, name: str, perfect: bool = False,
                staff_name: str = "", own: str | None = None) -> tuple[np.ndarray, dict]:
    img = np.full((H, W), 255, np.uint8)
    own = name if own is None else own
    if staff_name:  # an instructor's handwritten name across the top margin
        cv2.putText(img, staff_name, (W // 2 - 220, 72), HAND, 1.9, 35, 4, cv2.LINE_AA)
    label = f"{level} {number} {side}"
    cv2.rectangle(img, (90, 90), (W - 90, H - 90), 205, 2)
    cv2.putText(img, "Name", (130, 220), FONT, 1.0, 120, 2, cv2.LINE_AA)
    cv2.line(img, (240, 228), (760, 228), 170, 2)
    if own:
        cv2.putText(img, own, (270, 214), HAND, 1.5, 60, 3, cv2.LINE_AA)
    sh, sm = 4, rng.randint(0, 40)
    dur = rng.randint(5, 14)
    start, end = f"{sh}:{sm:02d}", f"{sh + (sm + dur) // 60}:{(sm + dur) % 60:02d}"
    cv2.putText(img, "Start", (860, 220), FONT, 0.9, 120, 2, cv2.LINE_AA)
    cv2.rectangle(img, (950, 165), (1090, 240), 170, 2)
    cv2.putText(img, start, (965, 222), HAND, 1.4, 60, 3, cv2.LINE_AA)
    cv2.putText(img, "Finish", (1110, 220), FONT, 0.9, 120, 2, cv2.LINE_AA)
    cv2.rectangle(img, (1210, 165), (1350, 240), 170, 2)
    cv2.putText(img, end, (1225, 222), HAND, 1.4, 60, 3, cv2.LINE_AA)
    (tw, _), _ = cv2.getTextSize(label, FONT, 1.5, 4)
    cv2.putText(img, label, (W - 130 - tw, 225), FONT, 1.5, 20, 4, cv2.LINE_AA)
    cv2.line(img, (130, 290), (W - 130, 290), 20, 4)
    cv2.putText(img, "Division with remainders", (130, 390), FONT, 1.3, 20, 3, cv2.LINE_AA)
    grade_table = []
    if side == "a":  # the grade box is printed on the front of each sheet
        bands = [("100%", "0", 0, 0, 100), ("~90%", "1~2", 1, 2, 90), ("~80%", "3~4", 3, 4, 80), ("~70%", "5~6", 5, 6, 70), ("69%~", "7~", 7, -1, 69)]
        gx, gy, cw, rh = 990, 305, 116, 48
        cv2.rectangle(img, (gx, gy), (gx + cw * len(bands), gy + 2 * rh), 90, 2)
        cv2.line(img, (gx, gy + rh), (gx + cw * len(bands), gy + rh), 140, 1)
        for i, (lab, mis, lo, hi, pc) in enumerate(bands):
            x0 = gx + i * cw
            if i:
                cv2.line(img, (x0, gy), (x0, gy + 2 * rh), 90, 2)
            (tw, _), _ = cv2.getTextSize(lab, FONT, 0.85, 2)
            cv2.putText(img, lab, (x0 + (cw - tw) // 2, gy + 34), FONT, 0.85, 20, 2, cv2.LINE_AA)
            (tw, _), _ = cv2.getTextSize(mis, FONT, 0.65, 1)
            cv2.putText(img, mis, (x0 + (cw - tw) // 2, gy + rh + 32), FONT, 0.65, 90, 1, cv2.LINE_AA)
            grade_table.append({"label": lab, "points": 0, "mistakes_min": lo, "mistakes_max": hi, "percent_min": pc,
                                "box_2d": [round(gy / H * 1000), round(x0 / W * 1000), round((gy + 2 * rh) / H * 1000), round((x0 + cw) / W * 1000)]})
    cv2.putText(img, "Divide. Write the remainder with R.  Example: 14 / 4 = 3 R2", (130, 450), FONT, 0.85, 110, 2, cv2.LINE_AA)
    questions = []
    for i, p in enumerate(_problems(level, number, side)):
        col, row = divmod(i, 5)
        x, y = 130 + col * 760, 640 + row * 300
        num = f"({i + 1})"
        cv2.putText(img, num, (x, y), FONT, 0.9, 120, 2, cv2.LINE_AA)
        (lw, lh), lb = cv2.getTextSize(num, FONT, 0.9, 2)
        nbox = [round((y - lh - 8) / H * 1000), round((x - 8) / W * 1000), round((y + lb + 6) / H * 1000), round((x + lw + 8) / W * 1000)]
        cv2.putText(img, str(p["n"]), (x + 80, y), FONT, 1.5, 20, 3, cv2.LINE_AA)
        (nw, _), _ = cv2.getTextSize(str(p["n"]), FONT, 1.5, 3)
        _div_sign(img, x + 100 + nw, y, 34, 20, 3)
        cv2.putText(img, f"{p['b']}  =", (x + 160 + nw, y), FONT, 1.5, 20, 3, cv2.LINE_AA)
        roll = 1.0 if perfect else rng.random()
        if roll < 0.05:
            written = ""
        elif roll < 0.17 and p["has_rem"]:
            written = p["answer"].split(" R")[0]
        elif roll < 0.27:
            q_wrong = int(p["answer"].split(" ")[0]) + rng.choice([-1, 1])
            written = f"{q_wrong} R{rng.randint(1, p['b'] - 1)}" if p["has_rem"] else str(q_wrong)
        else:
            written = p["answer"]
        ax = x + 400
        if written:
            cv2.putText(img, written, (ax + rng.randint(-10, 20), y + rng.randint(-8, 8)), HAND, rng.uniform(1.9, 2.3), rng.randint(45, 80), rng.randint(4, 6), cv2.LINE_AA)
        box = [round((y - 95) / H * 1000), round((ax - 20) / W * 1000), round((y + 45) / H * 1000), round((ax + 300) / W * 1000)]
        questions.append({"number": str(i + 1), "question": f"{p['n']} ÷ {p['b']} =", "student_answer": written,
                          "correct_answer": p["answer"], "working": p["working"], "skill": "Division with remainders", "box_2d": box,
                          "number_box_2d": nbox})
    # a little scanner texture
    noise = np.random.default_rng(rng.randint(0, 9999)).normal(0, 3, img.shape)
    img = np.clip(img.astype(np.float32) + noise, 0, 255).astype(np.uint8)
    return img, {"level": level, "sheet_number": number, "side": side, "time_start": start, "time_end": end, "total_minutes": 0,
                 "topic": "Division with remainders", "grade_table": grade_table, "questions": questions,
                 "written_name": staff_name, "own_name": own, "blank": False, "upside_down": False, "sheet_confidence": 0.97}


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
        level = s.get("level") or rng.choice(["A", "B", "C", "D"])
        start = int(s.get("next_sheet") or 1) if s.get("level") else rng.randint(1, 150)
        n = rng.randint(lo, hi)
        if rng.random() < p["repeat"]:
            start = max(1, start - rng.randint(1, min(10, start)))
        nums = list(range(start, min(start + n, 201)))
        mix = []
        if len(nums) > 2 and rng.random() < p["missing"]:
            nums.pop(rng.randint(1, len(nums) - 2))
            mix.append("missing sheet")
        if len(nums) > 2 and rng.random() < p["shuffle"]:
            rng.shuffle(nums)
            mix.append("shuffled")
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
        notes["students"].append({"name": s["name"], "sheets": label_range(level, nums), "written": write or "(none)", "mixups": mix})
        notes["mixups"] += len(mix)
    files = stack_parts(piles, mode, second_reversed=bool(opts.get("second_reversed", True)),
                        second_upside_down=bool(opts.get("second_upside_down", False)), seed=rng.randrange(10 ** 6))
    notes["sheets"] = sum(pl["count"] + (1 if pl["blank_after"] else 0) for pl in piles)
    return files, notes


def label_range(level: str, nums: list[int]) -> str:
    if not nums:
        return ""
    return f"{level} {min(nums)}" if len(nums) == 1 else f"{level} {min(nums)}\u2013{max(nums)}"
