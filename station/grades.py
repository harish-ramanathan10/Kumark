"""Sheet grades.

A Kumon sheet is two pages (front "a" and back "b"). The front page prints a
grade box, for example

    100%   ~90%   ~80%   ~70%   69%~
    0      —      1      2      3~        <- (mistakes)

or, on older sheets, "A ~90% | B ~70% | C ~50% | D 49%~" over "1~3 | 4~9 | ...".
The sheet's grade is the column that matches its number of mistakes, and that
column gets circled on the corrections PDF.

A mistake is any question on the sheet that is not fully correct.
"""
from __future__ import annotations

import re

# Used when the grade box can't be read: the usual newer bands, by percent.
DEFAULT_BANDS = [
    {"label": "100%", "points": 10, "percent_min": 100},
    {"label": "90%", "points": 9, "percent_min": 90},
    {"label": "80%", "points": 8, "percent_min": 80},
    {"label": "70%", "points": 7, "percent_min": 70},
    {"label": "69%~", "points": 6, "percent_min": 0},
]


def _int(v, default=-1) -> int:
    try:
        v = int(float(v))
    except (TypeError, ValueError):
        return default
    return v if v >= 0 else default


def points_for(label: str) -> int | None:
    """100% -> 10, ~90% -> 9, ~80% -> 8, ~70% -> 7, 69%~ (or lower) -> 6."""
    m = re.search(r"(\d{2,3})\s*%", label or "")
    if not m:
        return None
    p = int(m.group(1))
    if p >= 100:
        return 10
    if p >= 70 and not label.strip().endswith("~") and "or lower" not in label.lower():
        return p // 10
    return 6


def clean_table(table) -> list[dict]:
    """Tidy the grade box the AI read from a front page."""
    from .ai import clean_box
    out = []
    for c in table or []:
        if not isinstance(c, dict):
            continue
        label = str(c.get("label") or "").strip()[:12]
        if not label or label.lower().startswith(("grade", "mistake", "(mistake", "fehler", "gruppe")):
            continue
        pts = _int(c.get("points"), 0) or points_for(label)
        out.append({
            "label": label,
            "points": pts if pts and 0 < pts <= 10 else None,
            "mistakes_min": _int(c.get("mistakes_min")),
            "mistakes_max": _int(c.get("mistakes_max")),
            "percent_min": _int(c.get("percent_min")),
            "box": clean_box(c.get("box_2d") if "box_2d" in c else c.get("box")),
        })
    return out[:8]


def choose(bands: list[dict], mistakes: int, total: int) -> tuple[dict | None, int | None]:
    """The band for this many mistakes. Returns (band, index in bands)."""
    if not bands:
        return None, None
    by_mistakes = [b for b in bands if b["mistakes_min"] >= 0 or b["mistakes_max"] >= 0]
    if by_mistakes:
        prev_max = -1
        ranges = []
        for i, b in enumerate(bands):
            lo, hi = b["mistakes_min"], b["mistakes_max"]
            if lo < 0 and hi < 0:
                continue  # "—": this grade can't be reached on this sheet
            lo = lo if lo >= 0 else prev_max + 1
            hi = hi if hi >= 0 else 10 ** 6
            ranges.append((lo, hi, i))
            prev_max = max(prev_max, hi if hi < 10 ** 6 else lo)
        for lo, hi, i in ranges:
            if lo <= mistakes <= hi:
                return bands[i], i
        if ranges and mistakes < ranges[0][0]:
            return bands[ranges[0][2]], ranges[0][2]
        above = [r for r in ranges if r[0] > mistakes]
        r = min(above, key=lambda r: r[0]) if above else ranges[-1]
        return bands[r[2]], r[2]
    pct = 100.0 * (total - mistakes) / total if total else 0.0
    order = sorted(range(len(bands)), key=lambda i: -bands[i]["percent_min"])
    for i in order:
        if bands[i]["percent_min"] >= 0 and pct >= bands[i]["percent_min"]:
            return bands[i], i
    return bands[order[-1]], order[-1]


def column_box(table: list[dict], idx: int | None) -> list[int]:
    """The box to circle for grade column `idx`: the one the AI read, unless it plainly covers more than
    that one column (a box around the whole grade table, or the same box given for several columns).
    Then the column is worked out from the table's width, the 100% column a little wider, as printed."""
    if idx is None or not (0 <= idx < len(table)):
        return []
    boxes = [c.get("box") or [] for c in table]
    mine = boxes[idx]
    good = [b for b in boxes if len(b) == 4]
    n = len(table)
    if n < 2 or not good:
        return mine
    x0, x1 = min(b[1] for b in good), max(b[3] for b in good)
    span = x1 - x0
    if span <= 0:
        return mine

    def same(a, b):
        return len(a) == 4 and len(b) == 4 and sum(abs(a[k] - b[k]) for k in range(4)) <= 20

    too_wide = len(mine) == 4 and (mine[3] - mine[1]) > 1.8 * span / n
    repeated = len(mine) == 4 and sum(1 for b in boxes if same(b, mine)) > 1
    if len(mine) == 4 and not too_wide and not repeated:
        return mine
    weights = [1.4 if i == 0 and str(table[0].get("label", "")).startswith("100") else 1.0 for i in range(n)]
    unit = span / sum(weights)
    left = x0 + unit * sum(weights[:idx])
    ys = mine if len(mine) == 4 else good[0]
    return [ys[0], round(left), ys[2], round(left + unit * weights[idx])]


def sheets(pages: list[dict]) -> list[dict]:
    """Group pages into sheets and grade each sheet.

    Pages with the same level and sheet number form one sheet. Pages without a
    sheet number pair up in order (1-2, 3-4, ...).
    """
    groups: list[list[dict]] = []
    keyed: dict = {}
    loose: list[dict] = []
    for p in pages:
        if p.get("sheet_number"):
            k = (p.get("level") or "", p["sheet_number"])
            if k not in keyed:
                keyed[k] = []
                groups.append(keyed[k])
            keyed[k].append(p)
        else:
            if loose and len(loose[-1]) < 2:
                loose[-1].append(p)
            else:
                g = [p]
                loose.append(g)
                groups.append(g)
    out = []
    for g in groups:
        g = sorted(g, key=lambda p: ((p.get("side") or "z") != "a", p["page_no"]))
        qs = [q for p in g for q in p.get("questions") or []]
        if not qs and not any(p.get("status") == "graded" for p in g):
            continue
        mistakes = sum(1 for q in qs if q["mark"] < 1)
        front = next((p for p in g if p.get("grade_table")), g[0])
        table = front.get("grade_table") or []
        band, idx = choose(table, mistakes, len(qs))
        found = band is not None
        if band is None:
            band, idx = choose([{**b, "mistakes_min": -1, "mistakes_max": -1, "box": []} for b in DEFAULT_BANDS], mistakes, len(qs))
        p0 = g[0]
        if p0.get("sheet_number"):
            label = f"{p0.get('level') or ''} {p0['sheet_number']}".strip()
        elif len(g) > 1:
            label = f"Pages {g[0]['page_no']}–{g[-1]['page_no']}"
        else:
            label = p0.get("sheet_label") or f"Page {p0['page_no']}"
        out.append({
            "label": label,
            "page_ids": [p["id"] for p in g],
            "front_page_id": front["id"],
            "questions": len(qs),
            "mistakes": mistakes,
            "score": sum(q["mark"] for q in qs),
            "grade": band["label"],
            "points": band.get("points"),
            "grade_index": idx,
            "grade_from_box": found,
            "grade_box": column_box(table, idx) if found else [],
            "bands": [{"label": b["label"], "points": b.get("points")} for b in (table or DEFAULT_BANDS)],
        })
    return out
