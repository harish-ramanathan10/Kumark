"""Worksheet templates and answer keys.

Each worksheet side has a folder data/templates/<sheet_id>/ holding:
  blank.png      a clean scan (or render) of the unfilled sheet
  template.json  size, dpi and one answer region per question (in pixels)
  key.json       the answer key and marking rules
A sheet_id looks like "C-131-a" (level, number, side).
"""
from __future__ import annotations

import csv
import io
import json
import re
from pathlib import Path

import cv2
import numpy as np

from . import config

MM_PER_INCH = 25.4


def sheet_id(level: str, number: int, side: str) -> str:
    return f"{level.strip().upper()}-{int(number)}-{side.strip().lower()}"


def parse_sheet_id(sid: str) -> tuple[str, int, str]:
    m = re.fullmatch(r"\s*([A-Za-z0-9]+)[-\s]+(\d+)[-\s]*([abAB])\s*", sid)
    if not m:
        raise ValueError(f"Not a sheet id: {sid!r} (expected like C-131-a)")
    return m.group(1).upper(), int(m.group(2)), m.group(3).lower()


def display(sid: str) -> str:
    return sid.replace("-", " ")


def folder(sid: str) -> Path:
    return config.DIRS["templates"] / sid


def exists(sid: str) -> bool:
    return (folder(sid) / "template.json").exists() and (folder(sid) / "blank.png").exists()


def load(sid: str) -> dict:
    t = json.loads((folder(sid) / "template.json").read_text(encoding="utf-8"))
    t["sheet_id"] = sid
    return t


def load_blank(sid: str) -> np.ndarray:
    img = cv2.imread(str(folder(sid) / "blank.png"), cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise FileNotFoundError(f"No blank image for {sid}")
    return img


def save(sid: str, blank: np.ndarray | None, template: dict) -> dict:
    f = folder(sid)
    f.mkdir(parents=True, exist_ok=True)
    if blank is not None:
        if blank.ndim == 3:
            blank = cv2.cvtColor(blank, cv2.COLOR_BGR2GRAY)
        cv2.imwrite(str(f / "blank.png"), blank)
        h, w = blank.shape[:2]
        template["width_px"], template["height_px"] = w, h
    dpi = template.setdefault("dpi", config.get_settings().scan_dpi)
    template["width_mm"] = round(template["width_px"] / dpi * MM_PER_INCH, 2)
    template["height_mm"] = round(template["height_px"] / dpi * MM_PER_INCH, 2)
    level, number, side = parse_sheet_id(sid)
    template.update(level=level, number=number, side=side)
    template.setdefault("regions", [])
    template["regions"] = sorted(
        [{k: (int(v) if k != "q" else int(v)) for k, v in r.items() if k in ("q", "x", "y", "w", "h")} for r in template["regions"]],
        key=lambda r: r["q"],
    )
    template.pop("sheet_id", None)
    (f / "template.json").write_text(json.dumps(template, indent=2), encoding="utf-8")
    template["sheet_id"] = sid
    return template


def load_key(sid: str) -> dict:
    p = folder(sid) / "key.json"
    if not p.exists():
        return {"answers": {}, "rules": default_rules()}
    k = json.loads(p.read_text(encoding="utf-8"))
    k.setdefault("rules", default_rules())
    return k


def default_rules() -> dict:
    return {"equivalent_forms": True, "exact_fraction": True}


def save_key(sid: str, answers: dict, rules: dict | None = None, checked_by: str = "") -> dict:
    folder(sid).mkdir(parents=True, exist_ok=True)
    clean = {str(int(q)): str(a).strip() for q, a in answers.items() if str(a).strip() != ""}
    key = {"answers": clean, "rules": rules or default_rules(), "checked_by": checked_by}
    (folder(sid) / "key.json").write_text(json.dumps(key, indent=2), encoding="utf-8")
    return key


def key_complete(sid: str) -> bool:
    if not exists(sid):
        return False
    t = load(sid)
    k = load_key(sid)["answers"]
    return bool(t["regions"]) and all(str(r["q"]) in k for r in t["regions"])


def list_all() -> list[dict]:
    out = []
    base = config.DIRS["templates"]
    if not base.exists():
        return out
    for f in sorted(base.iterdir()):
        if not (f / "template.json").exists():
            continue
        try:
            t = load(f.name)
        except (json.JSONDecodeError, OSError):
            continue
        out.append({
            "sheet_id": f.name,
            "level": t.get("level"),
            "number": t.get("number"),
            "side": t.get("side"),
            "title": t.get("title", ""),
            "questions": len(t.get("regions", [])),
            "key_ready": key_complete(f.name),
        })
    out.sort(key=lambda r: (r["level"] or "", r["number"] or 0, r["side"] or ""))
    return out


def import_keys_csv(text: str) -> dict:
    """CSV columns: sheet_id (or level,number,side), then q1..qN.

    Example rows:
      sheet_id,q1,q2,q3
      C-131-a,9,4,7
    """
    reader = csv.DictReader(io.StringIO(text))
    saved, errors = [], []
    for i, row in enumerate(reader, start=2):
        row = {(k or "").strip().lower(): (v or "").strip() for k, v in row.items()}
        try:
            if row.get("sheet_id"):
                sid = sheet_id(*parse_sheet_id(row["sheet_id"]))
            else:
                sid = sheet_id(row["level"], int(row["number"]), row["side"])
        except (KeyError, ValueError) as e:
            errors.append(f"Row {i}: {e}")
            continue
        answers = {k[1:]: v for k, v in row.items() if re.fullmatch(r"q\d+", k) and v != ""}
        existing = load_key(sid)
        save_key(sid, {**existing["answers"], **answers}, existing.get("rules"))
        saved.append(sid)
    return {"saved": saved, "errors": errors}


def copy_regions(src: str, dst: str) -> dict:
    """Kumon sheets in one level usually share a layout: reuse the boxes."""
    t_src = load(src)
    t_dst = load(dst)
    sx = t_dst["width_px"] / t_src["width_px"]
    sy = t_dst["height_px"] / t_src["height_px"]
    t_dst["regions"] = [
        {"q": r["q"], "x": round(r["x"] * sx), "y": round(r["y"] * sy), "w": round(r["w"] * sx), "h": round(r["h"] * sy)}
        for r in t_src["regions"]
    ]
    if "score_box" in t_src:
        t_dst["score_box"] = {"x": round(t_src["score_box"]["x"] * sx), "y": round(t_src["score_box"]["y"] * sy)}
    return save(dst, None, t_dst)
