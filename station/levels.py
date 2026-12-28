"""Kumon Math levels and sheet positions."""
from __future__ import annotations

# Levels in order. Each level has 200 sheets, in booklets of 10.
LEVELS = ["7A", "6A", "5A", "4A", "3A", "2A", "A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M", "N", "O"]
SHEETS_PER_LEVEL = 200


def level_rank(level: str) -> int:
    level = (level or "").upper()
    if level in LEVELS:
        return LEVELS.index(level)
    return len(LEVELS) if level.startswith("X") else -1


def next_position(level: str, last_sheet: int) -> tuple[str, int]:
    """The sheet that comes just after `last_sheet` of `level`."""
    if last_sheet >= SHEETS_PER_LEVEL and level.upper() in LEVELS[:-1]:
        return LEVELS[LEVELS.index(level.upper()) + 1], 1
    return level, last_sheet + 1


def linear(level: str, sheet: int) -> int:
    """One running number across levels, so C 200 is followed by D 1."""
    return level_rank(level) * SHEETS_PER_LEVEL + int(sheet)


def follows(prev: tuple[str, int] | None, cur: tuple[str, int] | None) -> bool:
    """True when `cur` is the sheet straight after `prev`."""
    if not prev or not cur:
        return False
    return next_position(prev[0], prev[1]) == (cur[0], cur[1])


def label(level: str, first: int, last: int | None = None) -> str:
    if last is None or last == first:
        return f"{level} {first}"
    return f"{level} {first}\u2013{last}"
