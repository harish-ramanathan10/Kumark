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


def render_page(level: str, number: int, side: str, rng: random.Random, name: str, perfect: bool = False) -> tuple[np.ndarray, dict]:
    img = np.full((H, W), 255, np.uint8)
    label = f"{level} {number} {side}"
    cv2.rectangle(img, (90, 90), (W - 90, H - 90), 205, 2)
    cv2.putText(img, "Name", (130, 220), FONT, 1.0, 120, 2, cv2.LINE_AA)
    cv2.line(img, (240, 228), (760, 228), 170, 2)
    cv2.putText(img, name, (270, 214), HAND, 1.5, 60, 3, cv2.LINE_AA)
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
                 "topic": "Division with remainders", "grade_table": grade_table, "questions": questions}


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
