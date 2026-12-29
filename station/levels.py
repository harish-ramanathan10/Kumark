"""Kumon Math and Reading levels, and sheet positions.

Every level has 200 sheets, in booklets of 10. Math and Reading share some
level names (7A to 2A, and J, K, L) that sit at different points in each
sequence, so positions depend on the subject. Inside sorting and package
building a Reading level is carried as a key with an "R-" prefix ("R-J"),
so a position never needs the subject passed alongside it; everything shown
or saved uses the plain level as printed ("J").
"""
from __future__ import annotations

import re

MATH = ["7A", "6A", "5A", "4A", "3A", "2A", "A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M", "N", "O"]
READING = ["7A", "6A", "5A", "4A", "3A", "2A", "AI", "AII", "BI", "BII", "CI", "CII", "DI", "DII", "EI", "EII",
           "FI", "FII", "GI", "GII", "HI", "HII", "II", "III", "J", "K", "L"]
LEVELS = MATH  # kept for older imports
SHEETS_PER_LEVEL = 200
SUBJECTS = ("math", "reading")
PREFIX = "R-"
_SEQ = {"math": MATH, "reading": READING}
_ONLY_READING = set(READING) - set(MATH)
_ONLY_MATH = set(MATH) - set(READING)


def subject_name(s) -> str:
    """'math' or 'reading' from anything stored ("Math", "", None, "Reading")."""
    return "reading" if str(s or "").strip().lower() in ("reading", "english", "r") else "math"


def key(level: str, subject: str = "math") -> str:
    """A level as sorting carries it: the plain level for Math, "R-" and the level for Reading."""
    if not level:
        return level
    level = plain(level)
    return PREFIX + level if subject_name(subject) == "reading" else level


def plain(level: str) -> str:
    """The level as printed, without the Reading prefix."""
    level = str(level or "")
    return level[len(PREFIX):] if level.startswith(PREFIX) else level


def subject_of(level: str) -> str:
    return "reading" if str(level or "").startswith(PREFIX) else "math"


def _parse(level: str, subject: str | None) -> tuple[str, str]:
    level = str(level or "")
    if level.startswith(PREFIX):
        return "reading", level[len(PREFIX):].upper()
    return subject_name(subject), level.upper()


def level_rank(level: str, subject: str | None = None) -> int:
    subj, lv = _parse(level, subject)
    seq = _SEQ[subj]
    if lv in seq:
        return seq.index(lv)
    return len(seq) if subj == "math" and lv.startswith("X") else -1


def next_position(level: str, last_sheet: int, subject: str | None = None) -> tuple[str, int]:
    """The sheet that comes just after `last_sheet` of `level`, in the same form as `level` (key or plain)."""
    subj, lv = _parse(level, subject)
    seq = _SEQ[subj]
    if last_sheet >= SHEETS_PER_LEVEL and lv in seq[:-1]:
        nxt = seq[seq.index(lv) + 1]
        return (PREFIX + nxt if str(level).startswith(PREFIX) else nxt), 1
    return level, last_sheet + 1


def linear(level: str, sheet: int, subject: str | None = None) -> int:
    """One running number across a subject's levels, so C 200 is followed by D 1 (and CII 200 by DI 1)."""
    return level_rank(level, subject) * SHEETS_PER_LEVEL + int(sheet)


def follows(prev: tuple[str, int] | None, cur: tuple[str, int] | None) -> bool:
    """True when `cur` is the sheet straight after `prev`."""
    if not prev or not cur:
        return False
    return next_position(prev[0], prev[1]) == (cur[0], cur[1])


def label(level: str, first: int, last: int | None = None) -> str:
    level = plain(level)
    if last is None or last == first:
        return f"{level} {first}"
    return f"{level} {first}\u2013{last}"


_ROMAN = {"1": "I", "2": "II"}


def normalize(raw, subject: str | None = None) -> str:
    """A level as Kumark stores it, from however it was read or typed, or "" if it isn't one.

    Reading levels use Roman numerals: "A1", "A 1", "A-I" and "Al" become "AI";
    "I2" becomes "III" (level I, part II). With `subject` set, only that subject's
    levels are accepted."""
    v = str(raw or "").strip().upper().replace("LEVEL", "").strip()
    v = re.sub(r"[\s\-_.]+", "", v)
    if not v:
        return ""
    m = re.fullmatch(r"([A-H])(I{1,2}|1|2|L|LL)", v) or re.fullmatch(r"(I)(I{1,2}|1|2)", v)
    if m:
        part = m.group(2).replace("L", "I")
        part = _ROMAN.get(part, part)
        v = m.group(1) + part
    ok_math = v in MATH or bool(re.fullmatch(r"X[A-Z]{1,2}", v))
    ok_reading = v in READING
    if subject is None:
        return v if ok_math or ok_reading else ""
    return v if (ok_reading if subject_name(subject) == "reading" else ok_math) else ""


def guess_subject(level: str) -> str | None:
    """The subject a printed level can only belong to, or None when both have it (7A to 2A, J, K, L)."""
    lv = plain(level).upper()
    if lv in _ONLY_READING:
        return "reading"
    if lv in _ONLY_MATH or lv.startswith("X"):
        return "math"
    return None
