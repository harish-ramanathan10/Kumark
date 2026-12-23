"""Synthetic Kumon-style worksheets for demo mode, simulation and tests.

These are NOT Kumon material: they are simple division sheets drawn by Kumark
so the whole flow can be tried before real blank sheets are scanned in.
"""
from __future__ import annotations

import json
import random
from pathlib import Path

import cv2
import numpy as np

from . import templates

DPI = 300
W, H = int(8.5 * DPI), int(11 * DPI)  # US Letter at 300 dpi
FONT = cv2.FONT_HERSHEY_SIMPLEX
HAND = cv2.FONT_HERSHEY_SCRIPT_SIMPLEX


def _problems(level: str, number: int, side: str) -> list[tuple[str, str]]:
    seed = sum(ord(c) for c in level) * 1000 + number * 2 + (1 if side == "b" else 0)
    rng = random.Random(seed)
    out = []
    for _ in range(10):
        b = rng.randint(2, 9)
        a = rng.randint(2, 12 if level >= "C" else 9)
        out.append((f"{a * b} / {b} =", str(a)))
    return out


def _layout() -> list[tuple[int, int, int, int, int]]:
    """(q, problem_x, baseline_y, region_x, region_y) for 10 questions in 2 columns."""
    rows = []
    for i in range(10):
        col, row = divmod(i, 5)
        x = 180 + col * 1180
        y = 900 + row * 470
        rows.append((i + 1, x, y, x + 560, y - 150))
    return rows


REGION_W, REGION_H = 440, 220


def render_blank(level: str, number: int, side: str) -> tuple[np.ndarray, dict, dict]:
    img = np.full((H, W), 255, np.uint8)
    sid = templates.sheet_id(level, number, side)
    cv2.putText(img, "Name", (180, 300), FONT, 1.6, 120, 3, cv2.LINE_AA)
    cv2.line(img, (360, 310), (1300, 310), 170, 3)
    cv2.putText(img, "Time", (1420, 300), FONT, 1.6, 120, 3, cv2.LINE_AA)
    cv2.line(img, (1580, 310), (1900, 310), 170, 3)
    label = f"{level} {number} {side}"
    (tw, _), _ = cv2.getTextSize(label, FONT, 2.6, 7)
    cv2.putText(img, label, (W - 180 - tw, 310), FONT, 2.6, 20, 7, cv2.LINE_AA)
    cv2.line(img, (180, 400), (W - 180, 400), 20, 6)
    cv2.putText(img, "Division", (180, 560), FONT, 2.0, 20, 5, cv2.LINE_AA)
    cv2.putText(img, "Divide. Write the answer in the space provided.", (180, 650), FONT, 1.3, 110, 3, cv2.LINE_AA)
    # A few printed rules make the page easy to align (real sheets have plenty).
    cv2.rectangle(img, (150, 150), (W - 150, H - 150), 200, 3)
    regions = []
    probs = _problems(level, number, side)
    for (q, x, y, rx, ry), (text, ans) in zip(_layout(), probs):
        cv2.putText(img, f"({q})", (x, y), FONT, 1.3, 120, 3, cv2.LINE_AA)
        cv2.putText(img, text, (x + 120, y), FONT, 2.3, 20, 5, cv2.LINE_AA)
        regions.append({"q": q, "x": rx, "y": ry, "w": REGION_W, "h": REGION_H})
    cv2.putText(img, "kumark sample sheet - not Kumon material", (180, H - 200), FONT, 1.0, 150, 2, cv2.LINE_AA)
    template = {"title": "Division (sample)", "dpi": DPI, "regions": regions, "score_box": {"x": W - 420, "y": 520}}
    key = {str(q): ans for (q, *_), (_, ans) in zip(_layout(), probs)}
    return img, template, key


def install_samples(levels: dict[str, range] | None = None) -> list[str]:
    """Create sample templates + keys, e.g. {"B": range(1, 21), "C": range(121, 141)}."""
    levels = levels or {"B": range(81, 101), "C": range(121, 141)}
    made = []
    for level, numbers in levels.items():
        for n in numbers:
            for side in ("a", "b"):
                sid = templates.sheet_id(level, n, side)
                if templates.exists(sid):
                    continue
                img, tpl, key = render_blank(level, n, side)
                templates.save(sid, img, tpl)
                templates.save_key(sid, key, checked_by="sample generator")
                made.append(sid)
    return made


def fill(sid: str, rng: random.Random, wrong_rate: float = 0.12, blank_rate: float = 0.02) -> tuple[np.ndarray, dict]:
    """A filled-in copy of a sample sheet, plus the truth of what was written."""
    level, number, side = templates.parse_sheet_id(sid)
    img, tpl, key = render_blank(level, number, side)
    img = img.copy()
    cv2.putText(img, "Maya P.", (400, 290), HAND, 2.4, 60, 4, cv2.LINE_AA)
    cv2.putText(img, f"{rng.randint(4, 12)} min", (1600, 290), HAND, 2.0, 60, 4, cv2.LINE_AA)
    truth = {}
    for r in tpl["regions"]:
        q = r["q"]
        ans = key[str(q)]
        roll = rng.random()
        if roll < blank_rate:
            truth[q] = ""
            continue
        written = ans if roll > wrong_rate + blank_rate else str(int(ans) + rng.choice([-1, 1, 2]))
        truth[q] = written
        ox = r["x"] + 40 + rng.randint(-15, 25)
        oy = r["y"] + 160 + rng.randint(-20, 15)
        cv2.putText(img, written, (ox, oy), HAND, rng.uniform(3.4, 4.2), rng.randint(40, 80), rng.randint(6, 9), cv2.LINE_AA)
    return img, truth


def scan_effects(img: np.ndarray, rng: random.Random) -> np.ndarray:
    """Make a clean render look like a feeder scan: skew, shift, scale, noise."""
    h, w = img.shape
    angle = rng.uniform(-1.2, 1.2)
    scale = rng.uniform(0.985, 1.015)
    m = cv2.getRotationMatrix2D((w / 2, h / 2), angle, scale)
    m[0, 2] += rng.uniform(-30, 30)
    m[1, 2] += rng.uniform(-30, 30)
    out = cv2.warpAffine(img, m, (w, h), borderValue=245)
    noise = np.random.default_rng(rng.randint(0, 10**6)).normal(0, 4, out.shape)
    out = np.clip(out.astype(np.float32) + noise, 0, 255).astype(np.uint8)
    return cv2.GaussianBlur(out, (3, 3), 0)


def simulate_scan(sheet_ids: list[str], out_dir: Path, seed: int = 7) -> list[Path]:
    """Write scanned-looking PNGs for these sheets, with a truth sidecar for each."""
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    paths = []
    for i, sid in enumerate(sheet_ids, start=1):
        filled, truth = fill(sid, rng)
        scanned = scan_effects(filled, rng)
        p = out_dir / f"page_{i:04d}.png"
        cv2.imwrite(str(p), scanned)
        p.with_suffix(".truth.json").write_text(json.dumps({"sheet_id": sid, "truth": truth}), encoding="utf-8")
        paths.append(p)
    return paths
