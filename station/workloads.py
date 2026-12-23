"""Student workloads.

A workload is the list of set sizes a student repeats, such as [3, 4, 3].
When the sizes add up to a number that divides a 10-sheet booklet (1, 2, 5
or 10), sets are tied to the booklet itself: a 3 + 4 + 3 student's
packages are always sheets 1-3, 4-7 and 8-10 of each booklet, worked out from
the printed sheet numbers alone. Other workloads count on from where the
student's last package ended. An empty workload keeps everything a student
handed in together as one package.
"""
from __future__ import annotations

import re

from .levels import label, linear, next_position

PRESETS = [
    ([], "As handed in"),
    ([10], "1 booklet"),
    ([20], "2 booklets"),
    ([30], "3 booklets"),
    ([40], "4 booklets"),
    ([5, 5], "Halves"),
    ([3, 4, 3], "Thirds"),
    ([2, 3, 2, 3], "Quarters"),
    ([2, 2, 2, 2, 2], "Fifths"),
]


def parse(v) -> list[int]:
    """[3, 4, 3] from a list or from text such as "3, 4, 3" or "3+4+3"."""
    if v is None or v == "":
        return []
    if isinstance(v, list):
        parts = v
    else:
        text = str(v).strip()
        if text.startswith("["):
            text = text.strip("[]")
        parts = [p for p in re.split(r"[\s,+]+", text) if p]
    out = []
    for p in parts:
        try:
            n = int(float(p))
        except (TypeError, ValueError):
            raise ValueError(f"'{p}' isn't a number of sheets") from None
        if not 1 <= n <= 40:
            raise ValueError("Each set must be between 1 and 40 sheets")
        out.append(n)
    if sum(out) > 40:
        raise ValueError("A workload can cover at most 4 booklets (40 sheets)")
    return out


def describe(w: list[int]) -> str:
    for preset, name in PRESETS:
        if preset == w:
            return name
    return " + ".join(str(n) for n in w)


def anchored(w: list[int]) -> bool:
    """Sets follow the booklet when the sizes add up to 1, 2, 5 or 10."""
    return bool(w) and 10 % sum(w) == 0


def set_range(w: list[int], n: int) -> tuple[int, int, int]:
    """For a booklet-tied workload: (set index, first sheet, last sheet) of the set holding sheet n."""
    total = sum(w)
    off = (n - 1) % total
    start = n - off
    cum = 0
    for i, size in enumerate(w):
        if cum <= off < cum + size:
            return i, start + cum, start + cum + size - 1
        cum += size
    return len(w) - 1, start + total - w[-1], start + total - 1  # not reached


def slice_sheets(w: list[int], sheets: list[dict], pos: int = 0) -> list[dict]:
    """Cut one student's sheets into packages.

    `sheets` are dicts with "level" and "number" (any other keys are kept),
    already in level and sheet order. Returns packages:
    {"sheets": [...], "level", "first", "last", "expected": (first, last) or None,
     "index": workload index, "tags": [...], "missing": [numbers]}.
    """
    if not sheets:
        return []
    groups: list[dict] = []
    if not w:
        groups.append({"sheets": list(sheets), "expected": None, "index": None})
    elif anchored(w):
        by_key: dict = {}
        for sh in sheets:
            i, a, b = set_range(w, sh["number"])
            key = (linear(sh["level"], a), sh["level"], a, b, i)
            by_key.setdefault(key, []).append(sh)
        for key in sorted(by_key):
            _, lvl, a, b, i = key
            groups.append({"sheets": by_key[key], "expected": (a, b), "index": i})
    else:
        i = pos
        cur: list[dict] = []
        start = None
        for sh in sheets:
            lin = linear(sh["level"], sh["number"])
            size = w[i % len(w)]
            if start is not None and lin >= start + size:
                groups.append({"sheets": cur, "expected": None, "index": i, "_start": start, "_size": size})
                i += 1
                cur, start = [], None
            if start is None:
                start = lin
            cur.append(sh)
        if cur:
            groups.append({"sheets": cur, "expected": None, "index": i, "_start": start, "_size": w[i % len(w)]})
        for g in groups:  # expected range in that level's numbers
            f = g["sheets"][0]
            g["expected"] = (f["number"], f["number"] + g["_size"] - 1)
    out = []
    for g in groups:
        shs = g["sheets"]
        level = shs[0]["level"]
        nums = sorted({s["number"] for s in shs if s["level"] == level})
        other = sorted({(s["level"], s["number"]) for s in shs if s["level"] != level})
        first, last = nums[0], nums[-1]
        missing = [n for n in range(first, last + 1) if n not in nums]
        tags = []
        exp = g["expected"]
        if exp and not other:
            span = set(range(max(exp[0], 1), exp[1] + 1))
            if not span.issubset(set(nums)) and not missing:
                tags.append("part_set")
        if missing:
            tags.append("missing")
        out.append({"sheets": shs, "level": level, "first": first, "last": other[-1][1] if other else last,
                    "last_level": other[-1][0] if other else level, "expected": exp, "index": g["index"],
                    "tags": tags, "missing": missing})
    return out


def preview(w: list[int], level: str, next_sheet: int, pos: int = 0, count: int = 2) -> list[str]:
    """The next few packages for a student, such as ["C 131–133", "C 134–137"]."""
    if not level or not next_sheet:
        return []
    out = []
    lv, n = level, int(next_sheet)
    i = pos
    for _ in range(count):
        if not w:
            break
        if anchored(w):
            _, a, b = set_range(w, n)
            a = max(a, n)
        else:
            a, b = n, n + w[i % len(w)] - 1
            i += 1
        b = min(b, 200)
        out.append(label(lv, a, b))
        lv, n = next_position(lv, b)
    return out
