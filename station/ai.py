"""AI grading with Google Gemini.

For each scanned page Gemini reads the printed questions, reads what the
student wrote, solves every question itself, and awards 1, 0.5 or 0 marks
with a short correction note, a skill tag, a confidence and the location of
the answer on the page. A second, text-only call writes the summary for the
corrections document.
"""
from __future__ import annotations

import base64
import json
import random
import time

import requests

from . import config

API = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

GRADE_PROMPT = """You are an experienced Kumon math instructor grading one scanned page of a student's completed worksheet.

Work through the page like this:
1. Read the printed worksheet: its level and sheet label if printed (for example "C 131 a") and its topic.
2. Find EVERY question on the page in reading order, using the printed question numbers. Include questions the student left blank.
3. For each question:
   - question: the printed question, transcribed exactly.
   - student_answer: exactly what the student wrote as their final answer, including mistakes. "" if blank. Do not correct it.
   - working: solve the question yourself, carefully, in a few short steps.
   - correct_answer: the correct final answer, in the form the worksheet expects.
   - mark: 1, 0.5 or 0.
       1   = the final answer is fully correct.
       0.5 = partly correct: the right method with one small slip, an incomplete answer (for example a missing remainder or unit), a correct value in the wrong form, or a multi-part answer with only some parts right.
       0   = wrong, blank, or unreadable.
   - feedback: if the mark is below 1, one short, kind sentence telling the student what went wrong and how to fix it. "" if the mark is 1.
   - skill: a 2 to 5 word skill tag, for example "Division with remainders".
   - confidence: 0 to 1, how sure you are of this mark (consider handwriting clarity and your certainty in the solution).
   - box_2d: the box around the student's answer (or the empty answer space) as [ymin, xmin, ymax, xmax], each 0 to 1000 relative to the page.
4. Check every calculation twice before you award a mark. Never give marks for something the student did not write.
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
    },
    "required": ["number", "question", "student_answer", "working", "correct_answer", "mark", "feedback", "skill", "confidence", "box_2d"],
    "propertyOrdering": ["number", "question", "student_answer", "working", "correct_answer", "mark", "feedback", "skill", "confidence", "box_2d"],
}
SCHEMA_PAGE = {
    "type": "OBJECT",
    "properties": {
        "sheet_label": {"type": "STRING"},
        "topic": {"type": "STRING"},
        "questions": {"type": "ARRAY", "items": SCHEMA_QUESTION},
    },
    "required": ["sheet_label", "topic", "questions"],
    "propertyOrdering": ["sheet_label", "topic", "questions"],
}

SUMMARY_PROMPT = """You are a warm, precise Kumon instructor. Below are the graded results of one student's worksheets as JSON.
Write a short summary for the corrections document that the student and their parent will read.
- headline: one short sentence about how it went.
- overall_comment: 2 or 3 sentences, specific and encouraging.
- strengths: up to 3 short points.
- focus_areas: up to 3 short points naming the skills to practise, based on the questions that lost marks.
- next_steps: up to 3 short, concrete practice suggestions.
Use plain language a 9-year-old can follow. Do not invent questions or numbers that are not in the data."""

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


def _clean_question(q: dict, i: int) -> dict:
    box = q.get("box_2d") or []
    if not (isinstance(box, list) and len(box) == 4 and all(isinstance(x, (int, float)) for x in box)):
        box = []
    else:
        box = [max(0, min(1000, int(x))) for x in box]
        if box[2] <= box[0] or box[3] <= box[1]:
            box = []
    mark = snap_mark(q.get("mark", 0))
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
    }


# ------------------------------------------------------------------ Gemini
def _call(parts: list[dict], schema: dict, s: config.Settings, timeout: int = 180) -> dict:
    key = s.gemini_api_key
    if not key:
        raise AIError("No Gemini API key yet. Add it on the Settings screen.")
    body = {
        "contents": [{"role": "user", "parts": parts}],
        "generationConfig": {"temperature": 0, "responseMimeType": "application/json", "responseSchema": schema},
    }
    delay, last = 5.0, ""
    for _ in range(6):
        try:
            r = requests.post(API.format(model=s.gemini_model), headers={"x-goog-api-key": key, "Content-Type": "application/json"}, json=body, timeout=timeout)
        except requests.RequestException as e:
            last = f"network error ({e.__class__.__name__})"
            time.sleep(delay)
            delay = min(delay * 2, 60)
            continue
        if r.status_code == 429 and "limit: 0" in _error_message(r):
            raise ModelUnavailable(f"'{s.gemini_model}' is not included in this key's free tier.")
        if r.status_code in (429, 500, 502, 503, 504):
            last = f"HTTP {r.status_code}"
            time.sleep(delay)
            delay = min(delay * 2, 60)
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
            return json.loads(text)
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
            config.update_settings({"gemini_model": name})
            try:
                return _call(parts, schema, config.get_settings(), timeout)
            except ModelUnavailable:
                continue
            if len(tried) > 5:
                break
        raise AIError(f"{first} No other usable Gemini model was found for this key. Check the key in Google AI Studio.") from first


def grade_page(png: bytes, context: str, page_index: int, sample_truth: str = "") -> dict:
    s = config.get_settings()
    if s.ai_provider == "demo":
        return _demo_page(page_index, sample_truth)
    prompt = GRADE_PROMPT
    if context:
        prompt += f"\nContext from the instructor: {context}\n"
    if s.extra_instructions.strip():
        prompt += f"\nCentre marking rules (follow these):\n{s.extra_instructions.strip()}\n"
    parts = [{"text": prompt}, {"inline_data": {"mime_type": "image/png", "data": base64.b64encode(png).decode()}}]
    data = _call_auto(parts, SCHEMA_PAGE)
    qs = [_clean_question(q, i) for i, q in enumerate(data.get("questions") or [])]
    return {"sheet_label": str(data.get("sheet_label", "")).strip(), "topic": str(data.get("topic", "")).strip(), "questions": qs}


def summarize(student_name: str, pages: list[dict]) -> dict:
    s = config.get_settings()
    compact = [{"sheet": p.get("sheet_label"), "topic": p.get("topic"),
                "questions": [{"q": q["number"], "question": q["question_text"], "student": q["student_answer"],
                               "correct": q["correct_answer"], "mark": q["mark"], "skill": q["skill"]} for q in p["questions"]]} for p in pages]
    if s.ai_provider == "demo":
        return _demo_summary(compact)
    parts = [{"text": SUMMARY_PROMPT + f"\n\nStudent first name: {student_name.split(' ')[0]}\n\nResults:\n" + json.dumps(compact)}]
    data = _call_auto(parts, SCHEMA_SUMMARY, timeout=120)
    return {k: data.get(k) for k in ("headline", "overall_comment", "strengths", "focus_areas", "next_steps")}


def test_connection() -> dict:
    before = config.get_settings().gemini_model
    parts = [{"text": 'Reply with JSON {"ok": true, "answer": <the value of 17 * 3>}.'}]
    t0 = time.time()
    data = _call_auto(parts, {"type": "OBJECT", "properties": {"ok": {"type": "BOOLEAN"}, "answer": {"type": "INTEGER"}}, "required": ["ok", "answer"]}, timeout=60)
    model = config.get_settings().gemini_model
    return {"ok": bool(data.get("ok")), "answer": data.get("answer"), "model": model, "switched_from": before if model != before else None,
            "seconds": round(time.time() - t0, 1)}


# ------------------------------------------------------------------ demo
def _demo_page(page_index: int, sample_truth: str) -> dict:
    if not sample_truth:
        raise AIError("Demo mode can only grade Kumark's sample worksheets. Add a Gemini API key in Settings to grade real worksheets.")
    truth = json.loads(sample_truth)
    pages = truth.get("pages", [])
    if page_index >= len(pages):
        raise AIError("Sample worksheet page not recognised.")
    p = pages[page_index]
    rng = random.Random(f"{p['sheet_label']}-{page_index}")
    time.sleep(0.6)
    qs = []
    for i, q in enumerate(p["questions"]):
        sa, ca = q["student_answer"], q["correct_answer"]
        if sa == ca:
            mark, fb = 1.0, ""
        elif sa == "":
            mark, fb = 0.0, "This one was left blank. Have a go at every question, even if you are unsure."
        elif "R" in ca and sa == ca.split(" R")[0]:
            mark, fb = 0.5, "Great division! Don't forget to write the remainder too."
        else:
            mark, fb = 0.0, f"Check this one again: {q['question']} {ca}."
        conf = round(rng.uniform(0.86, 0.99) if rng.random() > 0.08 else rng.uniform(0.55, 0.78), 2)
        qs.append(_clean_question({**q, "mark": mark, "feedback": fb, "confidence": conf, "box_2d": q["box_2d"],
                                   "working": q.get("working", ""), "skill": q.get("skill", "Division")}, i))
    return {"sheet_label": p["sheet_label"], "topic": p.get("topic", "Division"), "questions": qs}


def _demo_summary(pages: list[dict]) -> dict:
    allq = [q for p in pages for q in p["questions"]]
    lost = [q for q in allq if q["mark"] < 1]
    halves = [q for q in lost if q["mark"] == 0.5]
    pct = sum(q["mark"] for q in allq) / max(1, len(allq))
    return {
        "headline": "Excellent work!" if pct >= 0.9 else "Good effort, with a few things to fix." if pct >= 0.7 else "Let's practise this level a little more.",
        "overall_comment": f"You answered {len(allq) - len(lost)} of {len(allq)} questions fully correctly. "
                           + ("Most mistakes were missing remainders, so slow down at the last step." if halves else "Keep checking each answer before moving on."),
        "strengths": ["Neat, clear working", "Strong times-table recall"],
        "focus_areas": ["Writing the remainder in every answer"] if halves else ["Checking answers carefully"],
        "next_steps": ["Redo the questions marked on this sheet", "Say the remainder out loud before writing it"],
    }
