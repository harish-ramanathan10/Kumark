"""Sorting a stack: pure functions with no database, so they can be tested hard.

The stack arrives as physical sheets in order, each with an up face and a
down face (one page each). Sorting:

1. pairs the two scanner passes (one side per pass) by position, using the
   sheet numbers only to choose between "same order" and "reversed";
2. turns upright any pass that came out upside down as a whole;
3. gives each sheet one identity (level and sheet number), fixing a single
   misread number from its neighbours;
4. splits the stack into runs: a new run starts at a staff-written name or
   wherever the next sheet doesn't follow on;
5. matches each run to a student from the name and from where the student
   left off. A run is filed automatically only when those clues agree;
   anything doubtful is left for staff to settle.
"""
from __future__ import annotations

import re
import unicodedata
from difflib import SequenceMatcher

from .levels import follows, label, level_rank, linear

# ------------------------------------------------------------------ pages and sheets


def page_ident(p: dict) -> tuple[str, int] | None:
    if p and p.get("level") and p.get("sheet_number"):
        return (p["level"], int(p["sheet_number"]))
    return None


def pair_passes(up: list[dict], down: list[dict], default_reversed: bool) -> dict:
    """Pair the up-face pass with the down-face pass (same length).

    Returns {"reversed": bool, "by": "numbers"|"setup", "agree": n, "disagree": n}.
    A pair agrees when both faces carry the same level and sheet number.
    """
    n = len(up)
    assert n == len(down)

    def score(rev: bool) -> tuple[int, int]:
        agree = disagree = 0
        for i in range(n):
            a, b = page_ident(up[i]), page_ident(down[n - 1 - i] if rev else down[i])
            if a and b:
                if a == b:
                    agree += 1
                else:
                    disagree += 1
        return agree, disagree

    same, rev = score(False), score(True)
    if same[0] - same[1] > rev[0] - rev[1]:
        return {"reversed": False, "by": "numbers", "agree": same[0], "disagree": same[1]}
    if rev[0] - rev[1] > same[0] - same[1]:
        return {"reversed": True, "by": "numbers", "agree": rev[0], "disagree": rev[1]}
    pick = rev if default_reversed else same
    return {"reversed": default_reversed, "by": "setup", "agree": pick[0], "disagree": pick[1]}


def locate_gap(up: list[dict], down: list[dict]) -> int | None:
    """When the two passes differ in length, the up-face position where the
    faces stop matching (best guess), or None if the numbers can't tell."""
    best = None
    for rev in (False, True):
        d = list(reversed(down)) if rev else down
        # match from the start until the faces stop agreeing
        k = 0
        known = 0
        while k < min(len(up), len(d)):
            a, b = page_ident(up[k]), page_ident(d[k])
            if a and b and a != b:
                break
            known += bool(a and b)
            k += 1
        if known and (best is None or k > best[0] or (k == best[0] and known > best[1])):
            best = (k, known)
    return best[0] if best else None


def turned_pages(pages: list[dict]) -> set:
    """Ids of pages to turn upright: every page of a pass whose readable pages
    are mostly upside down. A lone upside-down page in an upright pass is a
    sheet that really is upside down in the stack, so it is left alone."""
    readable = [p for p in pages if not p.get("blank")]
    if readable and sum(1 for p in readable if p.get("upside_down")) * 2 > len(readable):
        return {p["id"] for p in pages}
    return set()


def make_sheets(faces: list[tuple[dict, dict]]) -> list[dict]:
    """Physical sheets from (up page, down page) pairs, in stack order."""
    sheets = []
    for i, (u, d) in enumerate(faces):
        ids = [page_ident(u), page_ident(d)]
        # a sheet's identity: its front (side a) wins, else whichever face is readable
        ident = None
        for p in (u, d):
            if page_ident(p) and p.get("side") == "a":
                ident = page_ident(p)
                break
        if ident is None:
            known = [x for x in ids if x]
            if known:
                best = max((p for p in (u, d) if page_ident(p)), key=lambda p: p.get("sheet_confidence", 1))
                ident = page_ident(best)
        names = [p.get("written_name") for p in (u, d) if p.get("written_name")]
        owns = [p.get("own_name") for p in (u, d) if p.get("own_name")]
        sheets.append({
            "idx": i, "up": u, "down": d, "ident": ident, "read_ident": ident, "corrected": "",
            "name": names[0] if names else "", "own": owns[0] if owns else "",
            "worksheet": ident is not None,
            "turned": u.get("side") == "b" and d.get("side") == "a",
            "upside_down": bool(u.get("upside_down")) and not u.get("blank"),
            "faces_disagree": bool(ids[0] and ids[1] and ids[0] != ids[1]),
        })
    _fix_numbers(sheets)
    return sheets


def _fix_numbers(sheets: list[dict]) -> None:
    """One misread number between two neighbours that agree is put right:
    C 132, C 138, C 134 becomes C 132, C 133, C 134 (and C 132, G 133, C 134 too)."""
    ws = [s for s in sheets if s["worksheet"]]
    for k in range(1, len(ws) - 1):
        a, s, b = ws[k - 1]["ident"], ws[k], ws[k + 1]["ident"]
        if a and b and a[0] == b[0] and b[1] - a[1] == 2:
            want = (a[0], a[1] + 1)
            got = s["ident"]
            near = got[0] == want[0] and abs(got[1] - want[1]) <= 10  # a misread digit
            relabel = got[1] == want[1]  # a misread level letter
            unsure = min(s["up"].get("sheet_confidence", 1), s["down"].get("sheet_confidence", 1)) < 0.6
            around = {x["ident"] for x in ws[max(0, k - 12):k + 13] if x is not s}
            genuine = want in around or (got[0], got[1] - 1) in around or (got[0], got[1] + 1) in around
            if got != want and not s["name"] and not genuine and (near or relabel or unsure):
                s["corrected"] = f"Read as {label(*got)}, filed as {label(*want)}"
                s["ident"] = want


# ------------------------------------------------------------------ runs


def build_runs(sheets: list[dict]) -> list[dict]:
    """Split the stack into runs of sheets that belong together.

    A new run starts at a staff-written name, where a sheet doesn't follow on
    from the run's last sheet, or where the name on the sheet's own Name line
    is clearly a different student's. Then:
    - nameless runs that together with the run before them make one unbroken
      set of sheet numbers (a pile shuffled out of order) join that run;
    A nameless run that leads straight into a named run is settled when
    matching (the name may have been written on a later sheet).
    Runs are [start, end] spans of sheet positions; sheets that aren't
    worksheets (blank pages, notes) sit inside spans but never start or break one.
    """
    runs: list[dict] = []
    cur = None
    for s in sheets:
        if not s["worksheet"]:
            if cur is not None:
                cur["end"] = s["idx"]
            continue
        # the same sheet number again only carries on the run when it's the same
        # picture (a re-scan); otherwise it may well be the next student's pile
        same = cur is not None and s["ident"] == cur["last"] and _same_pic(s, cur["sheet"])
        other_owner = cur is not None and s["own"] and cur["own"] and _tokens(s["own"])[:1] != _tokens(cur["own"])[:1] \
            and SequenceMatcher(None, " ".join(_tokens(s["own"])), " ".join(_tokens(cur["own"]))).ratio() < 0.6
        if cur is None or s["name"] or other_owner or not (follows(cur["last"], s["ident"]) or same):
            cur = {"start": s["idx"], "end": s["idx"], "name": s["name"], "first": s["ident"], "last": s["ident"], "tags": [],
                   "own": s["own"], "idents": [s["ident"]], "sheet": s}
            runs.append(cur)
        else:
            cur["sheet"] = s
            cur["end"] = s["idx"]
            cur["last"] = s["ident"] if not same else cur["last"]
            cur["idents"].append(s["ident"])
            cur["own"] = cur["own"] or s["own"]
    by_idx = {s["idx"]: s for s in sheets}
    for r in runs:  # trailing non-worksheets belong to no run
        while r["end"] > r["start"] and not by_idx[r["end"]]["worksheet"]:
            r["end"] -= 1
    _join_shuffled(runs)
    for r in runs:
        r.pop("idents", None)
        r.pop("own", None)
        r.pop("sheet", None)
    return runs


def _same_pic(a: dict, b: dict) -> bool:
    from .pdfio import same_picture
    return same_picture(a["up"].get("fingerprint", ""), b["up"].get("fingerprint", "")) and \
        same_picture(a["down"].get("fingerprint", ""), b["down"].get("fingerprint", ""))


def split_at_others(runs: list[dict], sheets: list[dict], students: list[dict], expected: dict) -> list[dict]:
    """Split a run where it reaches the exact sheet another student is due to
    hand in next. A named pile carrying straight on into an unnamed one looks
    the same as one long pile, so the second part is left for staff to settle
    rather than guessed. The Name line, when it agrees with the run, keeps it whole."""
    due = {}
    for st in students:
        e = expected.get(st["id"])
        if e and e[0]:
            due.setdefault((e[0], e[1]), []).append(st)
    out = []
    for r in runs:
        rs = run_sheets(r, sheets)
        cut = None
        for s in rs[1:]:
            others = [st for st in due.get(s["ident"], []) if name_score(r.get("name") or "", st) < 0.85]
            if not others or s["name"]:
                continue
            first_own = next((x["own"] for x in rs if x["own"]), "")
            if s["own"] and first_own and _tokens(s["own"])[:1] == _tokens(first_own)[:1]:
                continue  # the student wrote the same name on both: one pile
            cut = s["idx"]
            break
        if cut is None:
            out.append(r)
            continue
        a = {**r, "end": cut - 1, "tags": list(r["tags"])}
        b = {**r, "start": cut, "name": "", "tags": sorted(set(r["tags"]) | {"split"})}
        out.append(a)
        out.extend(split_at_others([b], sheets, students, expected))
    return out


def _join_shuffled(runs: list[dict]) -> None:
    """Join nameless runs to the run before them when, together, they make one
    unbroken set of sheet numbers with no repeats, and the sheets really are
    out of order (not simply the next pile carrying on)."""
    i = 0
    while i < len(runs):
        base = runs[i]
        best = 0
        nums = list(base["idents"])
        mixed = False
        for k in range(i + 1, len(runs)):
            r = runs[k]
            if r["name"] or r["own"] and base["own"] and _tokens(r["own"])[:1] != _tokens(base["own"])[:1]:
                break
            if any(x in nums for x in r["idents"]) or len(set(r["idents"])) < len(r["idents"]):
                break
            if any(x[0] != nums[0][0] for x in r["idents"]):
                break
            lo, hi = min(linear(*x) for x in nums), max(linear(*x) for x in nums)
            if any(lo < linear(*x) < hi for x in r["idents"]):  # it fills a gap inside the pile: really shuffled
                mixed = True
            nums += r["idents"]
            lin = sorted(linear(*x) for x in nums)
            if mixed and lin == list(range(lin[0], lin[0] + len(lin))):
                best = k
        if best:
            joined = runs[i + 1:best + 1]
            base["end"] = joined[-1]["end"]
            base["idents"] = nums[:len(base["idents"]) + sum(len(r["idents"]) for r in joined)]
            base["last"] = max(base["idents"], key=lambda x: linear(*x))
            base["tags"] = sorted(set(base["tags"]) | {"reordered"})
            base["own"] = base["own"] or next((r["own"] for r in joined if r["own"]), "")
            del runs[i + 1:best + 1]
        i += 1


def run_sheets(run: dict, sheets: list[dict]) -> list[dict]:
    return [s for s in sheets if run["start"] <= s["idx"] <= run["end"] and s["worksheet"]]


# ------------------------------------------------------------------ names


def _tokens(name: str) -> list[str]:
    n = unicodedata.normalize("NFKD", str(name or "")).encode("ascii", "ignore").decode().lower()
    return [t for t in re.split(r"[^a-z']+", n.replace(".", " ")) if t]


def short_name(student: dict) -> str:
    """The name staff write: the student's short name, or first name and last initial."""
    if student.get("short_name"):
        return student["short_name"]
    t = str(student.get("name") or "").split()
    if len(t) > 1:
        return f"{t[0]} {t[-1][0]}."
    return t[0] if t else ""


def _sim(a: str, b: str) -> float:
    """How alike two name words are, 0 to 1. A short form counts as close
    (Chris and Christopher, Alex and Alexandra)."""
    if not a or not b:
        return 0.0
    if a == b:
        return 1.0
    r = SequenceMatcher(None, a, b).ratio()
    if min(len(a), len(b)) >= 3 and (a.startswith(b) or b.startswith(a)):
        r = max(r, 0.9)
    return r


def _surname_fit(w: str, last: str) -> float:
    """A written surname or initial against the student's surname."""
    if len(w) <= 2:  # an initial, or two letters ("P", "Pa")
        return 1.0 if last.startswith(w) else 0.0
    if last.startswith(w) or w.startswith(last):
        return 1.0
    return _sim(w, last)


def name_score(written: str, student: dict) -> float:
    """0 to 1: how well a handwritten name fits a student, whatever was
    written: "Maya P.", "Maya Patel", "Maya", "Patel, Maya", "Patel", "M. Patel", or a
    misspelling. Compared with the student's full name and their short name."""
    w = _tokens(written)
    if not w:
        return 0.0
    best = 0.0
    for cand in (_tokens(student.get("short_name") or ""), _tokens(student.get("name") or "")):
        if not cand:
            continue
        first, last = cand[0], cand[-1] if len(cand) > 1 else ""
        if w == cand:
            return 1.0
        if len(w) == 1:  # one word: the first name, or failing that the surname
            opts = [_sim(w[0], first) * 0.92]
            if last and len(w[0]) > 2:
                opts.append(_sim(w[0], last) * 0.8)
        else:
            opts = []
            for f, l, pen in ((w[0], w[-1], 1.0), (w[-1], w[0], 0.94)):  # first-last, or surname first
                sf = _sim(f, first)
                if not last:
                    opts.append(sf * 0.9 * pen)
                    continue
                if len(f) == 1 and len(l) > 2:  # "M. Patel": an initial, so the surname carries it
                    opts.append((0.9 if first.startswith(f) else 0.3) * _sim(l, last) * pen)
                    continue
                sl = _surname_fit(l, last)
                # the first name carries the match; the surname or initial confirms it
                opts.append(sf * (0.7 + 0.3 * sl) * pen if sl > 0 else sf * 0.55 * pen)
        best = max(best, *opts)
    return round(min(best, 1.0), 3)


def seq_fit(run_first: tuple[str, int], expected: tuple[str, int] | None) -> tuple[float, str]:
    """How well a run's first sheet fits where a student left off."""
    if not expected or not expected[0]:
        return -1.0, "new"  # nothing to compare with
    d = linear(*run_first) - linear(*expected)
    if d == 0:
        return 1.0, "next"
    if 1 <= d <= 10:
        return 0.6, "skipped"
    if -20 <= d < 0:
        return 0.4, "repeat"
    return 0.0, "far"


# ------------------------------------------------------------------ matching


def match_runs(runs: list[dict], sheets: list[dict], students: list[dict], expected: dict) -> list[dict]:
    """Match runs to students, in stack order.

    `expected` maps student id to (level, next sheet) at the start of the
    stack. Runs already settled by staff (state "confirmed") keep their
    student. Returns one result per run:
    {"student_id", "state": "auto"|"confirmed"|"unsure"|"unknown", "reason", "suggestions": [ids], "tags": []}
    """
    exp = dict(expected)
    out = []
    prev = None  # (run, result) of the run before, for a small gap
    for r in runs:
        rs = run_sheets(r, sheets)
        if not rs:
            out.append({"student_id": r.get("student_id"), "state": r.get("state") or "unknown", "reason": "", "suggestions": [], "tags": []})
            continue
        first = min((s["ident"] for s in rs), key=lambda x: linear(*x))
        last = max((s["ident"] for s in rs), key=lambda x: linear(*x))
        if r.get("state") == "confirmed" and r.get("student_id"):
            res = {"student_id": r["student_id"], "state": "confirmed", "reason": "", "suggestions": [], "tags": []}
        else:
            res = _decide(r, rs, first, students, exp)
            res = _small_gap(r, rs, res, prev, sheets, students, exp) or res
            res = _own_conflict(rs, res, students) or res
        sid = res["student_id"]
        if sid and res["state"] in ("auto", "confirmed"):
            fit = seq_fit(first, exp.get(sid))[1]
            if fit == "repeat":
                res["tags"].append("repeat")
            cur = exp.get(sid)
            nxt = _after(last)
            if not cur or not cur[0] or linear(*nxt) > linear(*cur):
                exp[sid] = nxt
        out.append(res)
        prev = (r, res)
    _name_later(runs, sheets, students, expected, out)
    return out


def _name_later(runs, sheets, students, expected, out) -> None:
    """A nameless run that leads straight into a filed named run belongs to that
    student (the name went on a later sheet), unless its Name line says
    otherwise or another student's next sheet is exactly where it starts."""
    for i in range(len(runs) - 1, -1, -1):
        r, res = runs[i], out[i]
        if r.get("name") or res["state"] in ("auto", "confirmed") or i + 1 >= len(runs):
            continue
        nxt, nres = runs[i + 1], out[i + 1]
        if not nxt.get("name") and "name_later" not in nres["tags"] or nres["state"] not in ("auto", "confirmed"):
            continue
        rs, ns = run_sheets(r, sheets), run_sheets(nxt, sheets)
        if not rs or not ns:
            continue
        last = max((x["ident"] for x in rs), key=lambda x: linear(*x))
        first_next = min((x["ident"] for x in ns), key=lambda x: linear(*x))
        if not follows(last, first_next):
            continue
        sid = nres["student_id"]
        st = next((x for x in students if x["id"] == sid), {})
        own = next((x["own"] for x in rs if x["own"]), "")
        if own and name_score(own, st) < 0.6:
            continue
        first = min((x["ident"] for x in rs), key=lambda x: linear(*x))
        if any(seq_fit(first, expected.get(x["id"]))[0] >= 0.4 for x in students if x["id"] != sid):
            continue
        if i > 0 and out[i - 1]["state"] in ("auto", "confirmed") and out[i - 1]["student_id"] != sid:
            ps = run_sheets(runs[i - 1], sheets)  # it could just as well be the end of the pile before
            if ps:
                plast = max((x["ident"] for x in ps), key=lambda x: linear(*x))
                if plast[0] == first[0] and 1 <= first[1] - plast[1] <= 3:
                    continue
        out[i] = {"student_id": sid, "state": "auto", "reason": "", "suggestions": [], "tags": ["name_later"]}


def _own_conflict(rs: list[dict], res: dict, students: list[dict]) -> dict | None:
    """Don't file a pile with a student when one of its sheets carries another
    student's name on its own Name line."""
    sid = res.get("student_id")
    if not sid or res["state"] != "auto":
        return None
    me = next((s for s in students if s["id"] == sid), {})
    for x in rs:
        if not x["own"] or name_score(x["own"], me) >= 0.8:
            continue
        other = max(students, key=lambda s: name_score(x["own"], s))
        if other["id"] != sid and name_score(x["own"], other) >= 0.85:
            return {"student_id": None, "state": "unsure",
                    "reason": f"This pile looks like {me.get('name')}'s, but sheet {x['idx'] + 1} has {other['name']} on its Name line.",
                    "suggestions": _uniq([sid, other["id"]]), "tags": []}
    return None


def _small_gap(r: dict, rs: list[dict], res: dict, prev, sheets: list[dict], students: list[dict], exp: dict) -> dict | None:
    """A nameless run straight after a filed run, one or two sheets further on in
    the same level, carries on that student's pile with sheets missing, as long
    as no other student's next sheet is exactly where this run starts."""
    if r.get("name") or res["state"] == "auto" or not prev:
        return None
    pr, pres = prev
    if not pres["student_id"] or pres["state"] not in ("auto", "confirmed"):
        return None
    prs = run_sheets(pr, sheets)
    if not prs:
        return None
    last = max((s["ident"] for s in prs), key=lambda x: linear(*x))
    first = min((s["ident"] for s in rs), key=lambda x: linear(*x))
    if first[0] != last[0] or not 2 <= first[1] - last[1] <= 3:
        return None
    sid = pres["student_id"]
    own = next((s["own"] for s in rs if s["own"]), "")
    if own and name_score(own, next((s for s in students if s["id"] == sid), {})) < 0.6:
        return None
    if any(seq_fit(first, exp.get(s["id"]))[0] >= 0.9 for s in students if s["id"] != sid):
        return None
    return {"student_id": sid, "state": "auto", "reason": "", "suggestions": [], "tags": ["gap"]}


def _after(ident: tuple[str, int]) -> tuple[str, int]:
    from .levels import next_position
    return next_position(ident[0], ident[1])


def _decide(r: dict, rs: list[dict], first: tuple[str, int], students: list[dict], exp: dict) -> dict:
    name = r.get("name") or ""
    own = next((s["own"] for s in rs if s["own"]), "")
    fits = {s["id"]: seq_fit(first, exp.get(s["id"])) for s in students}
    by_seq = sorted(students, key=lambda s: -fits[s["id"]][0])
    seq_sugg = [s["id"] for s in by_seq if fits[s["id"]][0] >= 0.4][:2]
    here = label(*first)
    if name:
        return _by_name(name, students, fits, exp, here, seq_sugg)
    strong = [s for s in students if fits[s["id"]][0] >= 0.9]
    possible = [s for s in students if fits[s["id"]][0] >= 0.4]
    unreadable = False
    own = rs[0]["own"]  # the Name line on the pile's first sheet: a later sheet's may belong to a pile that joined on
    if own:
        # the student's own name on the Name line counts as a name, like one written by staff
        res = _by_name(own, students, fits, exp, here, seq_sugg)
        if res["state"] == "auto" and "numbers_differ" in res["tags"]:
            # a child's handwriting is read less surely than staff's: with the numbers nowhere near, ask
            best = next(s for s in students if s["id"] == res["student_id"])
            e = exp.get(best["id"])
            why = f"{best['name']} is on {label(*e)} and this pile starts at {here}" if e else f"this pile starts at {here}"
            return {"student_id": None, "state": "unsure", "reason": f"The Name line reads “{own}”, but {why}.",
                    "suggestions": _uniq([best["id"]] + seq_sugg), "tags": []}
        if res["state"] != "unknown":
            return res
        unreadable = True  # it matches no student: go by the sheet numbers, flagged
    # no name at all: the sheet numbers must point at exactly one student
    tag = ["name_unclear"] if unreadable else ["no_name"]
    if "split" in (r.get("tags") or []) and not own:
        # split off because another student is due here: never guessed
        return {"student_id": None, "state": "unsure",
                "reason": f"These sheets ({here} onward) carry straight on from the pile before, but another student is due to hand in {here}.",
                "suggestions": _uniq([s["id"] for s in possible[:3]]), "tags": []}
    if len(strong) == 1 and len(possible) == 1:
        return {"student_id": strong[0]["id"], "state": "auto", "reason": "", "suggestions": [], "tags": tag}
    lead = f"The name reads “{own}”, which matches no student" if unreadable else "No name on this pile"
    if possible:
        return {"student_id": None, "state": "unsure",
                "reason": f"{lead}, and its sheets ({here} onward) fit {' and '.join(s['name'] for s in possible[:2])}." if len(possible) > 1
                else f"{lead}. Its sheets ({here} onward) are closest to {possible[0]['name']}.",
                "suggestions": _uniq([s["id"] for s in possible[:3]]), "tags": []}
    out = {"student_id": None, "state": "unknown", "reason": f"{lead}, and its sheets ({here} onward) don't follow on from any student.",
           "suggestions": [], "tags": []}
    if unreadable:
        out["new_name"] = own
    return out


def _by_name(name: str, students: list[dict], fits: dict, exp: dict, here: str, seq_sugg: list) -> dict:
    """File a named pile with the student whose name fits best. Sheet numbers
    break a tie between look-alike names, and stop a weak or one-letter match
    when another student fits the numbers and the named one doesn't."""
    scored = sorted(((name_score(name, s), s) for s in students), key=lambda t: -t[0])
    top = scored[0][0] if scored else 0.0
    if top < 0.5:
        return {"student_id": None, "state": "unknown", "reason": f"The name reads “{name}”, and no student matches it.",
                "suggestions": seq_sugg, "tags": [], "new_name": name}
    contenders = [s for sc, s in scored if sc >= 0.5 and top - sc < 0.1]
    fit = lambda s: fits[s["id"]][0]  # -1: no position yet; 0: nowhere near; up to 1: exactly where they left off
    if len(contenders) == 1:
        best = contenders[0]
        rivals = [s for sc, s in scored[1:] if sc >= 0.5 and fit(s) >= 0.4]
        if fit(best) == 0 and (rivals or top < 0.8):
            e = exp.get(best["id"])
            why = f"{best['name']} is on {label(*e)} and this pile starts at {here}" if e else f"this pile starts at {here}"
            return {"student_id": None, "state": "unsure", "reason": f"The name reads “{name}”, but {why}.",
                    "suggestions": _uniq([best["id"]] + [s["id"] for s in rivals] + seq_sugg), "tags": []}
        twins = [s for sc, s in scored[1:] if sc >= 0.5 and fit(best) >= 0.9 and fit(s) >= 0.9]
        if twins:  # a look-alike name at the very same sheets: one letter is all that tells them apart
            return {"student_id": None, "state": "unsure",
                    "reason": f"“{name}” is closest to {best['name']}, but {twins[0]['name']} is due to hand in the same sheets.",
                    "suggestions": _uniq([best["id"]] + [s["id"] for s in twins]), "tags": []}
        tags = ["name_unclear"] if top < 0.8 else []
        if fit(best) == 0:
            tags.append("numbers_differ")
        return {"student_id": best["id"], "state": "auto", "reason": "", "suggestions": [], "tags": tags}
    # look-alike names ("Maya" with two Mayas): the sheet numbers decide
    ranked = sorted(contenders, key=lambda s: -fit(s))
    if fit(ranked[0]) >= 0.6 and all(fit(s) == 0 for s in ranked[1:]):  # only one of them could have these sheets
        return {"student_id": ranked[0]["id"], "state": "auto", "reason": "", "suggestions": [], "tags": ["same_name"]}
    return {"student_id": None, "state": "unsure",
            "reason": f"“{name}” could be {' or '.join(s['name'] for s in contenders[:2])}, and the sheet numbers don't decide.",
            "suggestions": _uniq([s["id"] for s in contenders[:3]]), "tags": []}


def _uniq(ids: list) -> list:
    out = []
    for i in ids:
        if i and i not in out:
            out.append(i)
    return out[:3]


def sheet_order(sheets: list[dict]) -> list[dict]:
    """Sheets in level and sheet-number order (stack position breaks ties)."""
    return sorted(sheets, key=lambda s: (level_rank(s["ident"][0]), s["ident"][1], s["idx"]))
