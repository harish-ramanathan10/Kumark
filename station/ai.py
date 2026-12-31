"""AI grading with Google Gemini.

For each scanned page Gemini reads the printed questions, reads what the
student wrote, solves every question itself, and awards 1, 0.5 or 0 marks
with a short correction note, a skill tag, a confidence and the location of
the answer on the page. A second, text-only call writes the summary for the
corrections document.
"""
from __future__ import annotations

import base64
import io
import json
import random
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests

from . import config, grades, levels

DEMO_DELAY = float(__import__("os").environ.get("KUMARK_DEMO_DELAY", "0.5"))
API = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

GRADE_PROMPT = """You are an experienced Kumon instructor grading one scanned page of a student's completed worksheet, Math or Reading.

First read the page header:
- subject: "math" for a Kumon Math worksheet (numbers, calculations, algebra) or "reading" for a Kumon Reading worksheet (letters, words, sentences, passages, vocabulary, grammar).
- level: the printed Kumon level. Math levels look like "6A", "2A", "A", "C" or "J". Reading levels look like "7A", "2A", "AI", "AII", "BI", "CII", "HII", "II", "III" or "J", with Roman numerals I and II after the letter; write them that way ("AI", not "A1"). "" if not printed.
- sheet_number: the printed sheet number, for example 131. 0 if not printed.
- side: "a" or "b" if printed next to the sheet number, else "".
- time_start and time_end: the start and finish times the student wrote in the time boxes, as "H:MM". "" if not written.
- total_minutes: if the student or instructor wrote a total time in minutes, that number. 0 if not written.
- sheet_confidence: 0 to 1, how sure you are of the level and sheet number.
- written_name: a name handwritten by an instructor across the top margin, above the printed header, usually a first name and last initial such as "Maya P.". "" if there is none. Do not copy the name the student wrote on the printed Name line here.
- own_name: the name the student wrote on the printed Name line. "" if none.
- blank: true if the page has no printed worksheet on it (a blank page, a note or some other paper), else false.
- upside_down: true if the page appears upside down in the image, else false.
- grade_table: the printed grade box near the top of the front side of a sheet (for example "100% | ~90% | ~80% | ~70% | 69%~" with a "(mistakes)" row "0 | — | 1 | 2 | 3~", or "A ~90% | B ~70% | C ~50% | D 49%~" with "1~3 | 4~9 | 10~16 | 17~32"). One entry per grade column, left to right, leaving out row headers such as "(mistakes)" or "Grade":
    label: the grade exactly as printed, for example "100%", "~90%", "69%~" or "A".
    points: a points number printed for that grade, else 0.
    mistakes_min and mistakes_max: the mistakes range printed under that grade ("0" is 0 to 0, "2~3" is 2 to 3, "3~" is 3 to -1). Use -1 for both when it shows "—" or nothing.
    percent_min: the percentage in the label as a number (90 for "~90%", 100 for "100%"), -1 if none.
    box_2d: the box around that one grade column only (its grade cell and the mistakes cell under it) as [ymin, xmin, ymax, xmax], 0 to 1000 relative to the page. Each column gets its own box, never the whole grade table. It gets circled, so be precise.
  An empty list if this page has no grade box (back sides usually don't). The page may be photographed sideways or upside down: still read it and give boxes relative to the image as you see it.

Then grade every question on the page, in reading order, using the printed question numbers. Include questions left blank.
For each question:
- question: the printed question, transcribed exactly.
- student_answer: exactly what the student wrote as their final answer, including mistakes. "" if blank. Do not correct it.
- working: for Math, solve the question yourself, carefully: one short line with the key step and the answer. For Reading, one short line saying where the answer comes from (the line of the passage, the example, or the rule practised).
- correct_answer: the correct final answer, in the form the worksheet expects. For Reading, the answer the worksheet asks for, taken from the passage, the example or the instructions; for an open question, a short model answer.
- mark: 1, 0.5 or 0.
    1   = the final answer is fully correct.
    0.5 = the right answer, written slightly wrong. Math: the correct value in an unfinished or wrong form, such as a fraction not reduced (6/8 for 3/4), an improper fraction where a mixed number is asked, an expression not fully simplified, or a missing unit. Reading: the right word or idea with one spelling mistake, or a missing capital letter or end mark that the question practises.
    0   = wrong, blank, or unreadable. Any wrong or missing number, word or part makes the answer wrong, even after the right method: 27 ÷ 8 = 3 R4 (the answer is 3 R3) is 0, a missing remainder is 0, and a multi-part answer with one part wrong is 0.
  Reading answers: accept any wording that means the same and is supported by the passage, unless the question asks for exact words from the passage or a word copied from the example; then it must match.
- feedback: if the mark is below 1, exactly two short sentences (at most 30 words in total) for the instructor, in the third person about the student (never "you"): the first says what the student got wrong, the second says what they should practise to fix it. "" if the mark is 1.
- skill: a 2 to 5 word skill tag, for example "Division with remainders".
- confidence: 0 to 1, how sure you are of this mark (consider handwriting clarity and your certainty in the solution).
- box_2d: the box around all of the student's handwriting for this answer, wherever it is written (or the empty answer space), as [ymin, xmin, ymax, xmax], each 0 to 1000 relative to the page.
- number_box_2d: a tight box around the printed question number itself (for example "(3)" or "3."), as [ymin, xmin, ymax, xmax], each 0 to 1000 relative to the page. The instructor's mark is printed exactly on top of it, so be precise.
Reading the student's handwriting (children write messily; read carefully before you mark):
- An answer belongs to the question it sits beside, even when it is not where it should be: written on top of or through the printed "=" sign, shifted left or right, above or below the answer space, slanted, squeezed, or running past the space into the margin. Gather all of the handwriting that belongs to the question and read it as one answer.
- Printed marks are never part of the answer, even where pencil crosses them: the "=" sign, the question text, boxes and lines. A pencil stroke over the "=" sign is part of the answer only if it is part of a written digit or letter.
- Read every digit of a multi-digit answer, including digits that touch the "=" sign, overlap each other or run outside the answer space. Never drop the first or last digit because it sits outside the space.
- Only mark an answer blank when there really is no handwriting for that question. Faint, small or light pencil is still an answer.
- Crossed-out or erased work is not the answer; the final answer is what is left. Working in the margin is not the answer unless it is clearly the final answer.
- Children's digits are easy to misread: 1 and 7, 4 and 9, 5 and 6 and S, 0 and 6, 2 and Z, 3 written backwards, 8 written as two circles. Look again at every digit of an answer you are about to mark wrong. If the writing could fairly be read either as the correct answer or as a wrong one, give the reading you think is most likely and set confidence below 0.7, so an instructor checks it.
Check every calculation (Math) or every answer against the passage (Reading) twice before you award a mark. Never give marks for something the student did not write.
"""

SCHEMA_QUESTION = {
    "type": "OBJECT",
    "properties": {
        "number": {"type": "STRING"},
        "question": {"type": "STRING"},
        "student_answer": {"type": "STRING"},
        "working": {"type": "STRING"},
        "correct_answer": {"type": "STRING"},
        "mark": {"type": "NUMBER"},
        "feedback": {"type": "STRING"},
        "skill": {"type": "STRING"},
        "confidence": {"type": "NUMBER"},
        "box_2d": {"type": "ARRAY", "items": {"type": "INTEGER"}},
        "number_box_2d": {"type": "ARRAY", "items": {"type": "INTEGER"}},
    },
    "required": ["number", "question", "student_answer", "working", "correct_answer", "mark", "feedback", "skill", "confidence", "box_2d", "number_box_2d"],
    "propertyOrdering": ["number", "question", "student_answer", "working", "correct_answer", "mark", "feedback", "skill", "confidence", "box_2d", "number_box_2d"],
}
SCHEMA_GRADE = {
    "type": "OBJECT",
    "properties": {
        "label": {"type": "STRING"},
        "points": {"type": "INTEGER"},
        "mistakes_min": {"type": "INTEGER"},
        "mistakes_max": {"type": "INTEGER"},
        "percent_min": {"type": "INTEGER"},
        "box_2d": {"type": "ARRAY", "items": {"type": "INTEGER"}},
    },
    "required": ["label", "points", "mistakes_min", "mistakes_max", "percent_min", "box_2d"],
    "propertyOrdering": ["label", "points", "mistakes_min", "mistakes_max", "percent_min", "box_2d"],
}
SCHEMA_PAGE = {
    "type": "OBJECT",
    "properties": {
        "subject": {"type": "STRING", "enum": ["math", "reading"]},
        "level": {"type": "STRING"},
        "sheet_number": {"type": "INTEGER"},
        "side": {"type": "STRING"},
        "time_start": {"type": "STRING"},
        "time_end": {"type": "STRING"},
        "total_minutes": {"type": "NUMBER"},
        "sheet_confidence": {"type": "NUMBER"},
        "written_name": {"type": "STRING"},
        "own_name": {"type": "STRING"},
        "blank": {"type": "BOOLEAN"},
        "upside_down": {"type": "BOOLEAN"},
        "grade_table": {"type": "ARRAY", "items": SCHEMA_GRADE},
        "topic": {"type": "STRING"},
        "questions": {"type": "ARRAY", "items": SCHEMA_QUESTION},
    },
    "required": ["subject", "level", "sheet_number", "side", "time_start", "time_end", "total_minutes", "sheet_confidence", "written_name",
                 "own_name", "blank", "upside_down", "grade_table", "topic", "questions"],
    "propertyOrdering": ["subject", "level", "sheet_number", "side", "time_start", "time_end", "total_minutes", "sheet_confidence", "written_name",
                         "own_name", "blank", "upside_down", "grade_table", "topic", "questions"],
}

SUMMARY_RULES = """Write in the third person about the student, by first name or "they". Never address the student as "you", and never write to them directly.
- headline: one short sentence (at most 8 words) about how the booklet went.
- overall_comment: 3 or 4 sentences: how the student did overall, the pattern behind the marks they lost, and what they should practise next. Specific, factual and fair.
- strengths: up to 3 short points about what the student did well.
- focus_areas: up to 3 short points naming the skills the student should practise, based on the questions that lost marks.
- next_steps: up to 3 short, concrete suggestions for the instructor, such as what to assign or review with the student.
Use plain, professional language. Do not invent questions or numbers that are not in the data."""

SUMMARY_PROMPT = """You are an experienced Kumon instructor. Below are the graded results of every page in one student's worksheet booklet as JSON.
Write a summary of the booklet for the instructor who will read it. The student will not read it.
""" + SUMMARY_RULES

SUMMARY_MANY_PROMPT = """You are an experienced Kumon instructor. Below, as JSON, are the graded results of several worksheet booklets, each numbered and each belonging to one student.
Write a separate summary of each booklet for the instructor who will read it. The students will not read them.
Base each summary only on its own booklet's results. Return "summaries" with one entry per booklet, in the same order, each with "booklet" set to its number.
""" + SUMMARY_RULES

MULTI_NOTE = """
This request holds {n} separate page images, each introduced by its label ("Page 1", "Page 2", ...). They may come from different students.
Read and grade each image on its own, exactly as described above, as if it were the only page: never carry a name, answer or header from one image to another.
Return "pages" with exactly {n} entries, one per image, in the same order, each with "image" set to its page number.
Every box is relative to that page's own image."""


def _multi_schema(n: int) -> dict:
    item = {"type": "OBJECT", "properties": {"image": {"type": "INTEGER"}, **SCHEMA_PAGE["properties"]},
            "required": ["image", *SCHEMA_PAGE["required"]], "propertyOrdering": ["image", *SCHEMA_PAGE["propertyOrdering"]]}
    return {"type": "OBJECT", "properties": {"pages": {"type": "ARRAY", "items": item, "minItems": n, "maxItems": n}}, "required": ["pages"]}


SCHEMA_SUMMARY = {
    "type": "OBJECT",
    "properties": {
        "headline": {"type": "STRING"},
        "overall_comment": {"type": "STRING"},
        "strengths": {"type": "ARRAY", "items": {"type": "STRING"}},
        "focus_areas": {"type": "ARRAY", "items": {"type": "STRING"}},
        "next_steps": {"type": "ARRAY", "items": {"type": "STRING"}},
    },
    "required": ["headline", "overall_comment", "strengths", "focus_areas", "next_steps"],
}

SCHEMA_SUMMARIES = {
    "type": "OBJECT",
    "properties": {"summaries": {"type": "ARRAY", "items": {
        "type": "OBJECT", "properties": {"booklet": {"type": "INTEGER"}, **SCHEMA_SUMMARY["properties"]},
        "required": ["booklet", *SCHEMA_SUMMARY["required"]]}}},
    "required": ["summaries"],
}

class AIError(RuntimeError):
    pass


class ModelUnavailable(AIError):
    """The chosen model isn't available to this API key (retired, or not on its tier)."""


def snap_mark(v) -> float:
    try:
        v = float(v)
    except (TypeError, ValueError):
        return 0.0
    return min((0.0, 0.5, 1.0), key=lambda m: abs(m - v))


def clean_box(box) -> list[int]:
    """A [ymin, xmin, ymax, xmax] box on the 0-1000 scale, or [] if unusable."""
    if not (isinstance(box, list) and len(box) == 4 and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in box)):
        return []
    box = [max(0, min(1000, int(x))) for x in box]
    if box[2] <= box[0] or box[3] <= box[1]:
        return []
    return box


_VAR = re.compile(r"^[a-z]\s*=\s*", re.I)


def math_value(s: str):
    """The value of a simple Math answer: a number, a fraction, a mixed number, or a quotient with a
    remainder ("3 R4"). None for anything else (expressions, words), which is left to the AI."""
    from fractions import Fraction
    t = _VAR.sub("", str(s or "").strip()).replace("−", "-").replace(",", "")
    t = re.sub(r"\s+", " ", t)
    try:
        if m := re.fullmatch(r"(-?\d+) ?[rR] ?(\d+)", t):
            q, r = int(m[1]), int(m[2])
            return ("R", q, r) if r else Fraction(q)
        if m := re.fullmatch(r"(-?)(\d+) (\d+) ?/ ?(\d+)", t):
            v = int(m[2]) + Fraction(int(m[3]), int(m[4]))
            return -v if m[1] else v
        if m := re.fullmatch(r"(-?\d+) ?/ ?(-?\d+)", t):
            return Fraction(int(m[1]), int(m[2]))
        if re.fullmatch(r"-?\d+(\.\d+)?", t):
            return Fraction(t)
    except (ValueError, ZeroDivisionError):
        return None
    return None


def _wrong_value(student: str, correct: str) -> bool:
    """True when both answers are simple Math values and they differ: then it can't be a half mark."""
    a, b = math_value(student), math_value(correct)
    return a is not None and b is not None and a != b


def _clean_question(q: dict, i: int, subject: str = "math") -> dict:
    box = clean_box(q.get("box_2d"))
    nbox = clean_box(q.get("number_box_2d"))
    mark = snap_mark(q.get("mark", 0))
    if mark == 0.5 and subject != "reading" and _wrong_value(q.get("student_answer", ""), q.get("correct_answer", "")):
        mark = 0.0  # a half mark is for the right value written slightly wrong, never for a wrong value
    return {
        "number": str(q.get("number") or i + 1).strip(),
        "question": str(q.get("question", "")).strip(),
        "student_answer": str(q.get("student_answer", "")).strip(),
        "working": str(q.get("working", "")).strip(),
        "correct_answer": str(q.get("correct_answer", "")).strip(),
        "mark": mark,
        "feedback": "" if mark == 1 else str(q.get("feedback", "")).strip(),
        "skill": str(q.get("skill", "")).strip()[:60],
        "confidence": max(0.0, min(1.0, float(q.get("confidence", 0.5) or 0))),
        "box": box,
        "number_box": nbox,
    }


_TIME = re.compile(r"^\s*(\d{1,2})\s*[:.h]\s*(\d{2})\s*$")


def clean_level(v, subject: str | None = None) -> str:
    return levels.normalize(v, subject)


def clean_subject(v, level: str = "") -> str:
    """A page's subject: a level only one subject has decides, else what was read, else Math."""
    return levels.guess_subject(level) or (str(v).strip().lower() if str(v or "").strip().lower() in levels.SUBJECTS else "math")


def clean_time(v) -> str:
    m = _TIME.match(str(v or ""))
    if not m:
        return ""
    h, mi = int(m.group(1)), int(m.group(2))
    return f"{h}:{mi:02d}" if 0 <= h <= 23 and 0 <= mi <= 59 else ""


def minutes_between(start: str, end: str) -> float | None:
    """Minutes from start to end ("H:MM"), allowing a 12-hour clock."""
    if not start or not end:
        return None
    sh, sm = map(int, start.split(":"))
    eh, em = map(int, end.split(":"))
    d = (eh * 60 + em) - (sh * 60 + sm)
    if d <= 0:
        d += 12 * 60
    return float(d) if 0 < d <= 180 else None


def clean_name(v) -> str:
    """A handwritten name as read: letters, spaces, hyphens, apostrophes and dots, at most 40 characters."""
    v = re.sub(r"[^\w .'\-]", "", str(v or ""), flags=re.UNICODE)
    v = re.sub(r"\d", "", v)
    return re.sub(r"\s+", " ", v).strip()[:40]


def _bool(v) -> bool:
    return v is True or str(v).strip().lower() in ("true", "1", "yes")


def clean_page(data: dict) -> dict:
    try:
        sheet = int(float(data.get("sheet_number") or 0))
    except (TypeError, ValueError):
        sheet = 0
    side = str(data.get("side") or "").strip().lower()[:1]
    start, end = clean_time(data.get("time_start")), clean_time(data.get("time_end"))
    try:
        total = float(data.get("total_minutes") or 0)
    except (TypeError, ValueError):
        total = 0.0
    minutes = total if 0 < total <= 180 else minutes_between(start, end)
    level = clean_level(data.get("level"))
    subject = clean_subject(data.get("subject"), level)
    label = " ".join(x for x in (level, str(sheet) if sheet > 0 else "", side if side in ("a", "b") else "") if x)
    try:
        sconf = max(0.0, min(1.0, float(data.get("sheet_confidence", 1) if data.get("sheet_confidence") is not None else 1)))
    except (TypeError, ValueError):
        sconf = 0.5
    return {
        "sheet_confidence": sconf, "written_name": clean_name(data.get("written_name")), "own_name": clean_name(data.get("own_name")),
        "blank": _bool(data.get("blank")), "upside_down": _bool(data.get("upside_down")),
        "subject": subject, "level": level, "sheet_number": sheet if 0 < sheet < 10000 else None, "side": side if side in ("a", "b") else "",
        "time_start": start, "time_end": end, "minutes": minutes, "sheet_label": label,
        "topic": str(data.get("topic") or "").strip()[:80],
        "grade_table": grades.clean_table(data.get("grade_table")),
        "questions": [_clean_question(q, i, subject) for i, q in enumerate(data.get("questions") or []) if isinstance(q, dict)],
    }


# ------------------------------------------------------------------ Gemini
class _Gate:
    """How many Gemini calls run at once. After a rate-limit reply everyone waits
    the time Google asks for and fewer calls run at once; it opens up again as
    calls go through."""

    def __init__(self) -> None:
        self.cond = threading.Condition()
        self.active = 0
        self.until = 0.0
        self.limit: int | None = None
        self.ok = 0

    def acquire(self, cap: int) -> None:
        with self.cond:
            while True:
                lim = min(cap, self.limit or cap)
                wait = self.until - time.time()
                if self.active < lim and wait <= 0:
                    self.active += 1
                    return
                self.cond.wait(timeout=wait if wait > 0 else 0.5)

    def release(self) -> None:
        with self.cond:
            self.active -= 1
            self.cond.notify_all()

    def throttle(self, delay: float) -> None:
        with self.cond:
            self.until = max(self.until, time.time() + delay)
            self.limit = max(1, (self.limit or max(self.active, 1)) - 1)
            self.ok = 0

    def success(self, cap: int) -> None:
        with self.cond:
            if self.limit:
                self.ok += 1
                if self.ok >= 4:
                    self.limit, self.ok = self.limit + 1, 0
                    if self.limit >= cap:
                        self.limit = None
                self.cond.notify_all()


_GATE = _Gate()
_SWITCH = threading.Lock()


def parallel(fn, items: list, workers: int | None = None):
    """Run fn over items at the same time; yields (index, result or exception) as each finishes."""
    if not items:
        return
    n = max(1, min(workers or config.get_settings().ai_parallel, len(items), 16))
    pool = ThreadPoolExecutor(max_workers=n)
    try:
        futs = {pool.submit(fn, it): i for i, it in enumerate(items)}
        for f in as_completed(futs):
            try:
                yield futs[f], f.result()
            except Exception as e:  # noqa: BLE001  (the caller decides what a failure means)
                yield futs[f], e
    finally:
        pool.shutdown(wait=False, cancel_futures=True)


def _new_gen(model: str) -> bool:
    m = model.lower()
    return m.startswith("gemini-3") or m.startswith("gemini-4")


def _image(img: bytes, mime: str, level: str = "MEDIA_RESOLUTION_ULTRA_HIGH") -> dict:
    """An image part. Gemini 3 and later read it at the detail asked for (handwriting needs the most);
    _call drops the setting if a model doesn't take it."""
    part = {"inline_data": {"mime_type": mime, "data": base64.b64encode(img).decode()}}
    if _new_gen(config.get_settings().gemini_model):
        part["media_resolution"] = {"level": level}
    return part


def _generation_config(model: str, schema: dict) -> dict:
    cfg: dict = {"responseMimeType": "application/json", "responseSchema": schema}
    m = model.lower()
    if m.startswith("gemini-3") or m.startswith("gemini-4"):
        # Google's advice for Gemini 3: keep the default temperature. Lite models think minimally by
        # default; the others get a low thinking level, plenty for checking worksheet arithmetic.
        cfg["thinkingConfig"] = {"thinkingLevel": "minimal" if "lite" in m else "low"}
    else:
        cfg["temperature"] = 0
    return cfg


def _retry_after(r: requests.Response) -> float | None:
    """The wait Google asks for in a rate-limit reply, in seconds."""
    try:
        for d in r.json()["error"].get("details", []):
            if str(d.get("@type", "")).endswith("RetryInfo") and d.get("retryDelay"):
                return float(str(d["retryDelay"]).rstrip("s"))
    except Exception:  # noqa: BLE001
        pass
    try:
        return float((getattr(r, "headers", None) or {}).get("Retry-After", ""))
    except (TypeError, ValueError):
        return None


def _call(parts: list[dict], schema: dict, s: config.Settings, timeout: int = 180) -> dict:
    key = s.gemini_api_key
    if not key:
        raise AIError("No Gemini API key yet. Add it on the Settings screen.")
    body = {"contents": [{"role": "user", "parts": parts}], "generationConfig": _generation_config(s.gemini_model, schema)}
    cap = max(1, min(int(s.ai_parallel or 1), 16))
    delay, last = 3.0, ""
    for _ in range(7):
        _GATE.acquire(cap)
        try:
            r = requests.post(API.format(model=s.gemini_model), headers={"x-goog-api-key": key, "Content-Type": "application/json"}, json=body, timeout=timeout)
        except requests.RequestException as e:
            last = f"network error ({e.__class__.__name__})"
            time.sleep(delay)
            delay = min(delay * 2, 60)
            continue
        finally:
            _GATE.release()
        if r.status_code == 429 and "limit: 0" in _error_message(r):
            raise ModelUnavailable(f"'{s.gemini_model}' is not included in this key's free tier.")
        if r.status_code == 429:
            last = "HTTP 429"
            _GATE.throttle(min(_retry_after(r) or delay, 60))  # every call waits, not just this one
            delay = min(delay * 2, 60)
            continue
        if r.status_code in (500, 502, 503, 504):
            last = f"HTTP {r.status_code}"
            time.sleep(delay)
            delay = min(delay * 2, 60)
            continue
        if r.status_code == 400 and "resolution" in _error_message(r).lower() and any("media_resolution" in p for p in parts):
            for p in parts:  # a model that doesn't take a per-image detail level: send the images plainly
                p.pop("media_resolution", None)
            continue
        if r.status_code == 400 and "thinking" in _error_message(r).lower() and "thinkingConfig" in body["generationConfig"]:
            body["generationConfig"].pop("thinkingConfig")  # a model that doesn't take a thinking level
            continue
        if r.status_code in (400, 401, 403):
            msg = _error_message(r)
            if "API key" in msg or r.status_code in (401, 403):
                raise AIError(f"Gemini rejected the API key: {msg}")
            raise AIError(f"Gemini error: {msg}")
        if r.status_code == 404:
            raise ModelUnavailable(f"Model '{s.gemini_model}' is not available to this API key.")
        if r.status_code != 200:
            raise AIError(f"Gemini error {r.status_code}: {_error_message(r)}")
        data = r.json()
        try:
            cand = data["candidates"][0]
            text = "".join(p.get("text", "") for p in cand["content"]["parts"] if not p.get("thought"))
            out = json.loads(text)
            _GATE.success(cap)
            return out
        except (KeyError, IndexError, json.JSONDecodeError):
            reason = (data.get("candidates") or [{}])[0].get("finishReason", "")
            last = f"unreadable reply {reason}".strip()
            time.sleep(2)
            continue
    raise AIError(f"Gemini did not answer ({last}). If you are on the free tier you may have hit a rate limit: wait a minute and press Retry.")


def _error_message(r: requests.Response) -> str:
    try:
        return r.json()["error"]["message"][:300]
    except Exception:
        return r.text[:300]


MODELS_URL = "https://generativelanguage.googleapis.com/v1beta/models"
_SKIP = ("tts", "image", "live", "embedding", "audio", "robotics", "omni", "transcribe", "veo", "imagen", "lyria", "aqa", "learnlm", "gemma")


def list_models() -> list[str]:
    """Models this API key can use for generateContent, best first."""
    s = config.get_settings()
    if not s.gemini_api_key:
        raise AIError("No Gemini API key yet. Add it on the Settings screen.")
    try:
        r = requests.get(MODELS_URL, headers={"x-goog-api-key": s.gemini_api_key}, params={"pageSize": 1000}, timeout=30)
    except requests.RequestException as e:
        raise AIError(f"Could not reach Gemini ({e.__class__.__name__}). Check the internet connection.") from e
    if r.status_code != 200:
        raise AIError(f"Gemini rejected the API key: {_error_message(r)}")
    ids = []
    for m in r.json().get("models", []):
        name = m.get("name", "").split("/")[-1]
        if not name.startswith("gemini-") or "generateContent" not in m.get("supportedGenerationMethods", []):
            continue
        if any(k in name for k in _SKIP):
            continue
        ids.append(name)
    return rank_models(ids)


def rank_models(ids: list[str]) -> list[str]:
    import re as _re

    def key(name: str):
        m = _re.match(r"gemini-(\d+(?:\.\d+)?)-?(.*)", name)
        ver = float(m.group(1)) if m else 0.0
        rest = m.group(2) if m else name
        unstable = any(t in rest for t in ("preview", "exp", "latest")) or _re.search(r"-\d{2,}", rest) is not None
        kind = 0 if rest.startswith("flash") and "lite" not in rest else 1 if "lite" in rest else 2 if rest.startswith("pro") else 3
        return (unstable, kind, -ver, name)

    return sorted(dict.fromkeys(ids), key=key)


def _call_auto(parts: list[dict], schema: dict, timeout: int = 180) -> dict:
    """Call Gemini; if the chosen model isn't available to this key, switch to the
    best model the key can use, remember it in Settings, and try again."""
    s = config.get_settings()
    try:
        return _call(parts, schema, s, timeout)
    except ModelUnavailable as first:
        tried = {s.gemini_model}
        for name in list_models():
            if name in tried:
                continue
            tried.add(name)
            with _SWITCH:  # pages read at the same time switch model only once
                if config.get_settings().gemini_model in tried:
                    config.update_settings({"gemini_model": name})
            try:
                return _call(parts, schema, config.get_settings(), timeout)
            except ModelUnavailable:
                continue
            if len(tried) > 5:
                break
        raise AIError(f"{first} No other usable Gemini model was found for this key. Check the key in Google AI Studio.") from first


def grade_page(png: bytes, context: str, page_index: int, sample_truth: str = "", page_truth: str = "") -> dict:
    s = config.get_settings()
    if s.ai_provider == "demo":
        if page_truth:
            return _demo_page(0, json.dumps({"pages": [json.loads(page_truth)]}))
        return _demo_page(page_index, sample_truth)
    img, mime = _jpeg(png)
    page = clean_page(_call_auto([{"text": _prompt(context)}, _image(img, mime)], SCHEMA_PAGE))
    try:
        recheck(png, page)
    except AIError:
        pass  # the first reading stands; the second look is a bonus
    return page


RECHECK_PROMPT = """You are checking a Kumon worksheet marking. Each image below is a close-up of one question from a child's scanned worksheet, with the child's handwriting. A first look marked these answers wrong or blank; look again very carefully.
For each image, find the question numbered as given (other questions may show at the edges; ignore them) and read the child's final answer:
- The answer may be written on top of or through the printed "=" sign, shifted, above or below the answer space, slanted or running into the margin. Gather all of the handwriting for this question.
- Printed marks (the "=" sign, question text, lines and boxes) are never part of the answer.
- Read every digit, including ones touching the "=" sign or outside the space. Faint pencil is still an answer; crossed-out work is not.
- Children's digits are easy to misread (1/7, 4/9, 5/6/S, 0/6, 2/Z, backwards 3). Decide what the child most likely wrote.
Then mark it against the correct answer given, with the same rules as before: 1 fully correct; 0.5 only for the right answer written slightly wrong (a spelling slip, an unreduced fraction, a missing unit); 0 for anything wrong, missing or blank.
Return one entry per image, in order, with "item" set to its number: student_answer exactly as written ("" if there is truly nothing), mark, and confidence (0 to 1) in your reading."""

SCHEMA_RECHECK = {"type": "OBJECT", "properties": {"answers": {"type": "ARRAY", "items": {
    "type": "OBJECT", "properties": {"item": {"type": "INTEGER"}, "student_answer": {"type": "STRING"},
                                     "mark": {"type": "NUMBER"}, "confidence": {"type": "NUMBER"}},
    "required": ["item", "student_answer", "mark", "confidence"]}}}, "required": ["answers"]}

RECHECK_MAX = 14  # close-ups per request


def _crop(im, q: dict):
    """The question's row, from just left of its number to well past its answer space, a little above and
    below: room for an answer written in the wrong place. None when the page gave no boxes for it."""
    boxes = [b for b in (q.get("number_box"), q.get("box")) if b and len(b) == 4]
    if not boxes:
        return None
    y0, x0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
    y1, x1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
    h = max(y1 - y0, 40)
    y0, y1 = max(0, y0 - 0.6 * h), min(1000, y1 + 0.6 * h)
    x0, x1 = max(0, x0 - 25), min(1000, x1 + 180)  # past the answer space, short of the next column
    W, H = im.size
    crop = im.crop((int(x0 * W / 1000), int(y0 * H / 1000), int(x1 * W / 1000), int(y1 * H / 1000)))
    if crop.width < 600:  # small crops read better a little larger
        f = 600 / max(crop.width, 1)
        crop = crop.resize((int(crop.width * f), int(crop.height * f)))
    return crop


def recheck(png: bytes, page: dict) -> dict:
    """A second, close-up look at every answer the first reading didn't mark fully right: the question's row
    cut out of the scan and read on its own. Where the close look finds a better reading it wins; where the
    two looks disagree the question goes to Review. Changes `page` in place and returns it."""
    todo = [q for q in page.get("questions") or [] if q["mark"] < 1][:RECHECK_MAX]
    if not todo:
        return page
    from PIL import Image
    try:
        im = Image.open(io.BytesIO(png)).convert("L")
    except Exception:  # noqa: BLE001  (no picture to cut from)
        return page
    turn = bool(page.get("upside_down"))
    parts, sent = [{"text": RECHECK_PROMPT}], []
    for q in todo:
        crop = _crop(im, q)
        if crop is None:
            continue
        if turn:
            crop = crop.rotate(180)
        buf = io.BytesIO()
        crop.save(buf, "JPEG", quality=92)
        sent.append(q)
        parts += [{"text": f"Item {len(sent)}: question ({q['number']}) {q['question']} | correct answer: {q['correct_answer']} | "
                           f"first reading: {q['student_answer'] or '(blank)'}"},
                  _image(buf.getvalue(), "image/jpeg", "MEDIA_RESOLUTION_HIGH")]
    if not sent:
        return page
    got = _call_auto(parts, SCHEMA_RECHECK).get("answers")
    if not isinstance(got, list):
        return page
    by_item = {int(a.get("item") or 0): a for a in got if isinstance(a, dict)}
    for k, q in enumerate(sent, 1):
        a = by_item.get(k)
        if a:
            _merge_recheck(q, a, page.get("subject") or "math")
    return page


def _merge_recheck(q: dict, a: dict, subject: str) -> None:
    """Fold the close-up reading into the question."""
    mark = snap_mark(a.get("mark", 0))
    try:
        conf = max(0.0, min(1.0, float(a.get("confidence", 0.5) or 0)))
    except (TypeError, ValueError):
        conf = 0.5
    answer = str(a.get("student_answer", "")).strip()
    if mark == 0.5 and subject != "reading" and _wrong_value(answer, q["correct_answer"]):
        mark = 0.0
    if mark > q["mark"] and conf >= 0.6:
        # the close look found a better reading: take it, and let an instructor confirm unless it is sure
        q.update(student_answer=answer, mark=mark, confidence=min(conf, 0.95) if conf >= 0.85 else min(conf, 0.75))
        if mark == 1:
            q["feedback"] = ""
    elif mark != q["mark"] or (answer and answer.replace(" ", "") != q["student_answer"].replace(" ", "")):
        q["confidence"] = min(q["confidence"], 0.6)  # the two looks disagree: an instructor decides


_ONE_AT_A_TIME = threading.Event()


class _BadBatch(AIError):
    """Gemini's answer for several pages didn't line up with the pages sent."""


def _prompt(context: str = "") -> str:
    s = config.get_settings()
    prompt = GRADE_PROMPT
    if context:
        prompt += f"\nContext: {context}\n"
    if s.extra_instructions.strip():
        prompt += f"\nCentre marking rules (follow these):\n{s.extra_instructions.strip()}\n"
    return prompt


def grade_pages(items: list[dict], context: str = "") -> list[dict]:
    """Grade several pages in one request (fewer requests is what the free tier
    limits). Each item: png, and optionally page_index, sample_truth, page_truth.
    If the answer doesn't line up with the pages, they are graded one at a time."""
    if len(items) == 1 or config.get_settings().ai_provider == "demo" or _ONE_AT_A_TIME.is_set():
        return [grade_page(it["png"], context, it.get("page_index", 0), it.get("sample_truth", ""), it.get("page_truth", "")) for it in items]
    try:
        parts = [{"text": _prompt(context) + MULTI_NOTE.format(n=len(items))}]
        for k, it in enumerate(items, 1):
            img, mime = _jpeg(it["png"])
            parts += [{"text": f"Page {k}:"}, _image(img, mime)]
        got = _call_auto(parts, _multi_schema(len(items))).get("pages")
        if not isinstance(got, list) or len(got) != len(items) or not all(isinstance(g, dict) for g in got):
            raise _BadBatch("page count")
        nums = [g.get("image") for g in got]
        if sorted(nums) == list(range(1, len(items) + 1)):
            got = sorted(got, key=lambda g: g["image"])
        pages = [clean_page(g) for g in got]
    except (_BadBatch, ValueError, TypeError, AttributeError):
        pass
    except AIError as e:
        m = str(e)
        if "rejected the API key" in m or "No other usable" in m or ("did not answer" in m and "unreadable reply" not in m):
            raise  # one page at a time would fail the same way
        if m.startswith("Gemini error"):
            _ONE_AT_A_TIME.set()  # this model won't take several pages in one request: stop trying until Kumark restarts
    else:
        for it, page in zip(items, pages):
            try:
                recheck(it["png"], page)
            except AIError:
                pass
        return pages
    return [grade_page(it["png"], context, it.get("page_index", 0)) for it in items]


def _compact(pages: list[dict]) -> list[dict]:
    return [{"sheet": p.get("sheet_label"), "topic": p.get("topic"),
             "questions": [{"q": q["number"], "question": q["question_text"], "student": q["student_answer"],
                            "correct": q["correct_answer"], "mark": q["mark"], "skill": q["skill"]} for q in p["questions"]]} for p in pages]


_SUMMARY_KEYS = ("headline", "overall_comment", "strengths", "focus_areas", "next_steps")


def summarize_many(booklets: list[tuple[str, list[dict]]], limit_chars: int = 150_000) -> list:
    """Summaries for several booklets, as few requests as possible. Returns one
    summary dict (or the exception) per booklet, in order."""
    if config.get_settings().ai_provider == "demo" or len(booklets) <= 1:
        out = []
        for name, pages in booklets:
            try:
                out.append(summarize(name, pages))
            except Exception as e:  # noqa: BLE001
                out.append(e)
        return out
    data = [{"booklet": k, "student": (name.split(" ")[0] or "The student"), "results": _compact(pages)} for k, (name, pages) in enumerate(booklets, 1)]
    chunks, cur, size = [], [], 0
    for d in data:
        n = len(json.dumps(d))
        if cur and (size + n > limit_chars or len(cur) >= 12):
            chunks.append(cur)
            cur, size = [], 0
        cur.append(d)
        size += n
    if cur:
        chunks.append(cur)
    out: list = [None] * len(booklets)
    for chunk in chunks:
        try:
            got = _call_auto([{"text": SUMMARY_MANY_PROMPT + "\n\nBooklets:\n" + json.dumps(chunk)}], SCHEMA_SUMMARIES, timeout=180).get("summaries")
            by = {g.get("booklet"): g for g in got or [] if isinstance(g, dict)}
            if set(by) != {d["booklet"] for d in chunk} and isinstance(got, list) and len(got) == len(chunk):
                by = {d["booklet"]: g for d, g in zip(chunk, got) if isinstance(g, dict)}
            for d in chunk:
                g = by.get(d["booklet"])
                if g and g.get("headline"):
                    out[d["booklet"] - 1] = {k: g.get(k) for k in _SUMMARY_KEYS}
        except AIError as e:
            if "rejected the API key" in str(e):
                for d in chunk:
                    out[d["booklet"] - 1] = e
    for k, v in enumerate(out):  # anything missing gets its own request
        if v is None:
            try:
                out[k] = summarize(*booklets[k])
            except Exception as e:  # noqa: BLE001
                out[k] = e
    return out

def _jpeg(png: bytes) -> tuple[bytes, str]:
    """A page as a compact JPEG: a fraction of the PNG's size, the same detail for reading handwriting."""
    try:
        from PIL import Image
        im = Image.open(io.BytesIO(png))
        im = im.convert("L") if im.mode in ("L", "LA", "1", "P") else im.convert("RGB")
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=90, optimize=False)
        return buf.getvalue(), "image/jpeg"
    except Exception:  # noqa: BLE001
        return png, "image/png"


def summarize(student_name: str, pages: list[dict]) -> dict:
    s = config.get_settings()
    compact = _compact(pages)
    if s.ai_provider == "demo":
        return _demo_summary(compact, student_name.split(" ")[0] or "The student")
    parts = [{"text": SUMMARY_PROMPT + f"\n\nStudent first name: {student_name.split(' ')[0]}\n\nResults:\n" + json.dumps(compact)}]
    data = _call_auto(parts, SCHEMA_SUMMARY, timeout=120)
    return {k: data.get(k) for k in _SUMMARY_KEYS}


STUDENT_PROMPT = """You are an experienced Kumon instructor. Below, as JSON, are the facts about one student's recent work in one subject
(Math or Reading): their accuracy and its trend, speed, the skills losing marks, repeated mistakes, blank answers, and the summaries
of their latest booklets. A first draft written from the numbers is included.
Write an overall summary of this student for the instructor who will read it. The student will not read it.
Write in the third person, by first name or "they". Never address the student as "you".
- headline: one short sentence (at most 8 words) on how the student is doing overall.
- overview: 2 or 3 sentences: where they are, how their accuracy and speed are moving, and the main thing holding them back.
- insights: up to 4 short findings, each with tone "good" or "watch", a title (at most 8 words, with the key number) and a detail (one short sentence).
- actions: up to 3 concrete next steps for the instructor, each one sentence starting with a verb, such as what to review, repeat or assign.
Use only the facts given: do not invent numbers, skills or sheets. Plain, professional language."""

SCHEMA_STUDENT = {
    "type": "OBJECT",
    "properties": {
        "headline": {"type": "STRING"},
        "overview": {"type": "STRING"},
        "insights": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
            "tone": {"type": "STRING", "enum": ["good", "watch"]}, "title": {"type": "STRING"}, "detail": {"type": "STRING"}},
            "required": ["tone", "title", "detail"]}},
        "actions": {"type": "ARRAY", "items": {"type": "STRING"}},
    },
    "required": ["headline", "overview", "insights", "actions"],
}


def summarize_student(facts: dict, draft: dict) -> dict:
    """An overall summary of one student for the instructor, from the facts about their work."""
    data = {k: v for k, v in facts.items() if k not in ("key", "name")}
    parts = [{"text": STUDENT_PROMPT + "\n\nFacts:\n" + json.dumps(data) + "\n\nDraft:\n" + json.dumps(draft)}]
    out = _call_auto(parts, SCHEMA_STUDENT, timeout=120)
    ins = [{"tone": i.get("tone") if i.get("tone") in ("good", "watch") else "watch", "title": str(i.get("title") or "")[:90],
            "detail": str(i.get("detail") or "")[:200]} for i in (out.get("insights") or []) if isinstance(i, dict) and i.get("title")]
    acts = [str(a)[:200] for a in (out.get("actions") or []) if str(a or "").strip()]
    if not out.get("headline") or not out.get("overview"):
        raise AIError("Gemini's student summary was incomplete")
    return {"headline": str(out["headline"])[:90], "overview": str(out["overview"])[:600], "insights": ins[:4], "actions": acts[:3]}


def test_connection() -> dict:
    before = config.get_settings().gemini_model
    parts = [{"text": 'Reply with JSON {"ok": true, "answer": <the value of 17 * 3>}.'}]
    t0 = time.time()
    data = _call_auto(parts, {"type": "OBJECT", "properties": {"ok": {"type": "BOOLEAN"}, "answer": {"type": "INTEGER"}}, "required": ["ok", "answer"]}, timeout=60)
    model = config.get_settings().gemini_model
    return {"ok": bool(data.get("ok")), "answer": data.get("answer"), "model": model, "switched_from": before if model != before else None,
            "seconds": round(time.time() - t0, 1)}


# ------------------------------------------------------------------ demo
def _close_spelling(a: str, b: str) -> bool:
    from difflib import SequenceMatcher
    a, b = a.strip().lower(), b.strip().lower()
    return bool(a and b and a != b and len(b) >= 3 and SequenceMatcher(None, a, b).ratio() >= 0.8)


def _demo_page(page_index: int, sample_truth: str) -> dict:
    if not sample_truth:
        raise AIError("Demo mode only grades Kumark's sample worksheets. Add a Gemini key in Settings to grade real ones.")
    truth = json.loads(sample_truth)
    pages = truth.get("pages", [])
    if page_index >= len(pages):
        raise AIError("Sample worksheet page not recognised.")
    p = pages[page_index]
    if p.get("blank"):
        time.sleep(DEMO_DELAY / 2)
        return clean_page({**p, "questions": []})
    rng = random.Random(f"{p.get('sheet_number')}{p.get('side')}-{page_index}")
    time.sleep(DEMO_DELAY)
    qs = []
    for q in p["questions"]:
        sa, ca = q["student_answer"], q["correct_answer"]
        if sa == ca:
            mark, fb = 1.0, ""
        elif sa == "":
            mark, fb = 0.0, "The student left this question blank. They should attempt every question, even when unsure."
        elif "R" in ca and sa == ca.split(" R")[0] and p.get("subject") != "reading":
            mark, fb = 0.0, "The student left out the remainder. They should always finish with R and what is left over."
        elif p.get("subject") == "reading" and _close_spelling(sa, ca):
            mark, fb = 0.5, f"The student had the right answer but spelt it “{sa}”. They should check spelling against the passage."
        else:
            mark, fb = 0.0, f"The student's answer is wrong; the correct answer is {ca}. {q.get('working') or 'They should check each step again.'}".strip()
        conf = round(rng.uniform(0.86, 0.99) if rng.random() > 0.08 else rng.uniform(0.55, 0.78), 2)
        qs.append({**q, "mark": mark, "feedback": fb, "confidence": conf})
    return clean_page({**p, "questions": qs})


def _demo_summary(pages: list[dict], name: str = "The student") -> dict:
    allq = [q for p in pages for q in p["questions"]]
    lost = [q for q in allq if q["mark"] < 1]
    halves = [q for q in lost if q["mark"] == 0.5]
    pct = sum(q["mark"] for q in allq) / max(1, len(allq))
    return {
        "headline": "Excellent booklet." if pct >= 0.9 else "Solid booklet with a few slips." if pct >= 0.7 else "Needs more practice at this level.",
        "overall_comment": f"{name} got {len(allq) - len(lost)} of {len(allq)} questions fully correct. "
                           + ("Some answers were right but written slightly wrong. " if halves else "The mistakes were small slips rather than gaps in method. " if lost else "Every answer was right, with tidy working throughout. ")
                           + ("Checking each answer before moving on would catch most of these. " if lost else "")
                           + (f"{name} is ready to move on once the corrections are done." if pct >= 0.9 else f"{name} would benefit from more practice at this level."),
        "strengths": ["Neat, clear working", "Steady pace through the booklet"],
        "focus_areas": ["Checking spelling and the form of each answer"] if halves else ["Checking answers carefully"],
        "next_steps": ["Have them redo the questions marked wrong"] + (["Review remainders with them before the next set"] if halves else ["Remind them to check each answer before moving on"]),
    }
