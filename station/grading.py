"""Grading: read each answer crop with AI, compare it to the key, decide
whether a tutor needs to look.

The AI only TRANSCRIBES what the student wrote. Right/wrong is decided by
plain code against the answer key, which is what makes accuracy measurable.
"""
from __future__ import annotations

import base64
import hashlib
import json
import random
import re
import time
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import cv2
import numpy as np
import requests

from . import config, db

BLANK_INK = 0.004  # share of dark pixels below which an answer box counts as empty

PROMPT = """You are reading a child's handwritten answers on a math worksheet.
Each image that follows is one answer box, labelled with its question number.
Transcribe EXACTLY what the child wrote. Do not solve the problem and do not
correct mistakes. Rules:
- digits only where digits are written; keep a minus sign if written
- a remainder as "<quotient> R<remainder>" (e.g. "4 R2")
- a fraction as "a/b", a mixed number as "w a/b", a decimal with a point
- if the box is empty, text is ""
- confidence: 0 to 1, how sure you are that your transcription matches the ink
- legible: false if the writing cannot be read with reasonable certainty
Return one JSON object per image, in the same order."""

SCHEMA = {
    "type": "ARRAY",
    "items": {
        "type": "OBJECT",
        "properties": {
            "q": {"type": "INTEGER"},
            "text": {"type": "STRING"},
            "confidence": {"type": "NUMBER"},
            "legible": {"type": "BOOLEAN"},
        },
        "required": ["q", "text", "confidence", "legible"],
    },
}


@dataclass
class Reading:
    q: int
    text: str
    confidence: float
    legible: bool
    source: str  # gemini, cache, simulated, none


class ReaderError(RuntimeError):
    pass


def crop_png(img: np.ndarray) -> bytes:
    ok, buf = cv2.imencode(".png", img)
    if not ok:
        raise ReaderError("Could not encode crop")
    return buf.tobytes()


def crop_hash(png: bytes) -> str:
    return hashlib.sha1(png).hexdigest()


# ------------------------------------------------------------------ readers
def read_page(items: list[dict], scan_path: str | None = None) -> list[Reading]:
    """items: [{"q": 1, "png": bytes}, ...] for one page. Uses cache first."""
    s = config.get_settings()
    results: dict[int, Reading] = {}
    missing = []
    for it in items:
        row = db.one("SELECT * FROM ai_cache WHERE crop_hash=?", (crop_hash(it["png"]),))
        if row:
            results[it["q"]] = Reading(it["q"], row["read_text"] or "", row["confidence"] or 0, bool(row["legible"]), "cache")
        else:
            missing.append(it)
    if missing:
        if s.demo_mode or s.ai_provider == "none":
            for it in missing:
                results[it["q"]] = Reading(it["q"], "", 0.0, False, "none")
        elif s.ai_provider == "simulated":
            for r in _read_simulated(missing, scan_path):
                results[r.q] = r
        elif s.ai_provider == "gemini":
            fresh = _read_gemini(missing, s)
            for r in fresh:
                results[r.q] = r
            for it in missing:
                r = results.get(it["q"])
                if r and r.source == "gemini":
                    db.run(
                        "INSERT OR REPLACE INTO ai_cache (crop_hash, model, read_text, confidence, legible, created_at) VALUES (?,?,?,?,?,?)",
                        (crop_hash(it["png"]), s.gemini_model, r.text, r.confidence, int(r.legible), time.time()),
                    )
        else:
            raise ReaderError(f"Unknown AI provider {s.ai_provider!r}")
    return [results.get(it["q"], Reading(it["q"], "", 0.0, False, "none")) for it in items]


def _read_simulated(items: list[dict], scan_path: str | None) -> list[Reading]:
    truth = {}
    if scan_path:
        side = Path(scan_path).with_suffix(".truth.json")
        if side.exists():
            truth = json.loads(side.read_text(encoding="utf-8"))["truth"]
    rng = random.Random(scan_path or "x")
    out = []
    for it in items:
        q = it["q"]
        if str(q) not in truth:
            out.append(Reading(q, "", 0.0, False, "simulated"))
            continue
        conf = rng.uniform(0.86, 0.99) if rng.random() > 0.06 else rng.uniform(0.45, 0.8)
        out.append(Reading(q, truth[str(q)], round(conf, 2), True, "simulated"))
    return out


def _read_gemini(items: list[dict], s: config.Settings) -> list[Reading]:
    key = s.gemini_api_key
    if not key:
        raise ReaderError("No Gemini API key. Add GEMINI_API_KEY to the .env file (see README), or turn on demo mode.")
    parts: list[dict] = [{"text": PROMPT}]
    for it in items:
        parts.append({"text": f"Question {it['q']}:"})
        parts.append({"inline_data": {"mime_type": "image/png", "data": base64.b64encode(it["png"]).decode()}})
    body = {
        "contents": [{"role": "user", "parts": parts}],
        "generationConfig": {"temperature": 0, "responseMimeType": "application/json", "responseSchema": SCHEMA},
    }
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{s.gemini_model}:generateContent"
    delay = 4.0
    last = ""
    for attempt in range(5):
        try:
            resp = requests.post(url, headers={"x-goog-api-key": key, "Content-Type": "application/json"}, json=body, timeout=90)
        except requests.RequestException as e:
            last = f"network error: {e}"
            time.sleep(delay)
            delay *= 2
            continue
        if resp.status_code in (429, 500, 503):  # free-tier rate limit or busy: wait and retry
            last = f"HTTP {resp.status_code}"
            time.sleep(delay)
            delay *= 2
            continue
        if resp.status_code != 200:
            raise ReaderError(f"Gemini error {resp.status_code}: {resp.text[:300]}")
        return _parse_gemini(resp.json(), items)
    raise ReaderError(f"Gemini did not answer after retries ({last}). Free-tier limits may be reached; try again in a minute.")


def _parse_gemini(data: dict, items: list[dict]) -> list[Reading]:
    try:
        text = "".join(p.get("text", "") for p in data["candidates"][0]["content"]["parts"])
        rows = json.loads(text)
    except (KeyError, IndexError, json.JSONDecodeError) as e:
        raise ReaderError(f"Unexpected Gemini response: {str(data)[:300]}") from e
    by_q = {}
    for i, r in enumerate(rows):
        q = int(r.get("q", items[i]["q"] if i < len(items) else -1))
        by_q[q] = Reading(q, str(r.get("text", "")).strip(), float(r.get("confidence", 0) or 0), bool(r.get("legible", True)), "gemini")
    return [by_q.get(it["q"], Reading(it["q"], "", 0.0, False, "gemini")) for it in items]


# --------------------------------------------------------------- comparing
_REM = re.compile(r"^(-?\d+)\s*(?:r|rem|remainder)\s*(\d+)$")


def normalize(text: str) -> str:
    t = (text or "").strip().lower()
    t = t.replace("\u2212", "-").replace("\u2013", "-").replace("\u00f7", "/").replace("\u2044", "/")
    t = re.sub(r"=+\s*$", "", t).strip()
    t = re.sub(r"\s*/\s*", "/", t)
    m = _REM.match(re.sub(r"\s+", " ", t))
    if m:
        return f"{int(m.group(1))}r{int(m.group(2))}"
    t = re.sub(r"(?<=\d),(?=\d{3}\b)", "", t)  # 1,000 -> 1000
    t = re.sub(r"\s+", " ", t)
    return t


def _as_number(t: str) -> Fraction | None:
    try:
        if re.fullmatch(r"-?\d+ \d+/\d+", t):
            w, f = t.split(" ")
            frac = Fraction(f)
            return Fraction(int(w)) + (frac if not w.startswith("-") else -frac)
        if re.fullmatch(r"-?\d+(\.\d+)?|-?\d+/\d+", t):
            return Fraction(t)
    except (ValueError, ZeroDivisionError):
        return None
    return None


def is_valid_answer(text: str) -> bool:
    t = normalize(text)
    return t == "" or bool(_REM.match(t) or re.fullmatch(r"-?\d+r\d+", t) or _as_number(t) is not None)


def compare(read: str, key: str, rules: dict) -> bool:
    a, b = normalize(read), normalize(key)
    if a == b:
        return True
    if not rules.get("equivalent_forms", True):
        return False
    na, nb = _as_number(a), _as_number(b)
    if na is None or nb is None or na != nb:
        return False
    if rules.get("exact_fraction", True) and ("/" in b) != ("/" in a):
        return False  # 0.5 vs 1/2: Kumon expects the form taught on the sheet
    if rules.get("exact_fraction", True) and "/" in a and "/" in b:
        fa = Fraction(a.split(" ")[-1])
        written_den = int(a.split(" ")[-1].split("/")[1])
        return written_den == fa.denominator  # must be in lowest terms
    return True


def route(reading: Reading, ink_ratio: float, threshold: float) -> tuple[bool, str]:
    """Return (needs_review, reason)."""
    if reading.source == "none":
        return True, "No AI reading (offline or demo mode without a saved result)"
    looks_blank = ink_ratio < BLANK_INK
    if looks_blank and reading.text == "":
        return False, ""
    if looks_blank and reading.text != "":
        return True, "Box looks empty but something was read"
    if not looks_blank and reading.text == "":
        return True, "Ink in the box but nothing was read"
    if not reading.legible:
        return True, "Writing hard to read"
    if not is_valid_answer(reading.text):
        return True, f"'{reading.text}' is not a number"
    if reading.confidence < threshold:
        return True, f"AI only {round(reading.confidence * 100)}% sure"
    return False, ""
