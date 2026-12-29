"""Scan stack: drive the scanner, then start reading by itself.

Pressing Scan stack makes a stack and scans everything in the feeder. With a
one-sided scanner Kumark then waits for the stack to go back in, turned over,
and scans the other side as soon as the feeder has paper again (or when Scan
now is pressed, for scanners that can't tell). Then reading starts.
"""
from __future__ import annotations

import threading
import time

from . import config, devices, levels, samples, stacks, students

_STATE: dict[int, dict] = {}
_LOCK = threading.Lock()
_GO: dict[int, threading.Event] = {}
FLIP_TIMEOUT = 15 * 60


def state(stack_id: int) -> dict | None:
    with _LOCK:
        st = _STATE.get(stack_id)
        return dict(st) if st else None


def _set(stack_id: int, **kw) -> None:
    with _LOCK:
        _STATE.setdefault(stack_id, {}).update(kw)


def test_files(opts: dict, mode: str) -> tuple[list, dict]:
    """A generated test stack from the students, each pile starting where they're up to."""
    roster = students.list_all()
    if not roster:
        raise devices.DeviceError("Add some students first")
    where = stacks._expected(0, roster)
    roster = [{**s, "level": levels.plain(where[s["id"]][0]), "next_sheet": where[s["id"]][1], "sheet_known": 1}
              if where.get(s["id"]) else s for s in roster]
    return samples.test_stack(roster, opts, mode)


def saved_test_options() -> dict:
    import json
    try:
        return json.loads(config.get_settings().test_options or "{}")
    except ValueError:
        return {}


def start(account_id: int | None, test_options: dict | None = None) -> dict:
    """Scan stack. With test_options, a generated test stack goes through the same steps as paper."""
    if test_options is None and not devices.scanner_ready():
        raise devices.DeviceError("Choose a scanner in Settings first")
    with _LOCK:
        if any(s.get("step") in ("scanning", "flip") for s in _STATE.values()):
            raise devices.DeviceError("The scanner is already scanning a stack")
    mode = config.get_settings().scanner_mode
    files, notes = None, None
    if test_options is not None or config.get_settings().scanner_device == devices.DEMO_SCANNER:
        opts = test_options if test_options is not None else (saved_test_options() or {**samples.SCRAMBLE["some"], "count": 4, "sheets_max": 4})
        files, notes = test_files({**opts, "per_part": 10 ** 6}, mode)  # a simulated feeder takes the whole stack at once
    st = stacks.create(account_id)
    sid = st["id"]
    if files is not None:
        devices.demo_load(sid, files)
    _GO[sid] = threading.Event()
    _set(sid, step="scanning", side=1, message="")
    threading.Thread(target=_run, args=(sid,), daemon=True).start()
    out = with_state(stacks.get(sid))
    if notes is not None:
        out["notes"] = notes  # what was mixed up, for checking a test stack
    return out


def scan_now(stack_id: int) -> dict:
    """Go on to the second side straight away."""
    ev = _GO.get(stack_id)
    if ev:
        ev.set()
    return with_state(stacks.get(stack_id))


def retry(stack_id: int) -> dict:
    st = state(stack_id)
    if not st or st.get("step") != "error":
        raise devices.DeviceError("Nothing to try again")
    _GO[stack_id] = threading.Event()
    side = st.get("side", 1)
    _set(stack_id, step="scanning", message="")
    threading.Thread(target=_run, args=(stack_id, side), daemon=True).start()
    return with_state(stacks.get(stack_id))


def with_state(stack: dict) -> dict:
    stack["scan"] = state(stack["id"])
    return stack


def _run(stack_id: int, side: int = 1) -> None:
    from . import db
    both = config.get_settings().scanner_mode == "both_sides"
    try:
        if side == 1:
            _set(stack_id, step="scanning", side=1)
            pdf = devices.scan_feeder(stack_id, 0 if both else 1, both)
            stacks.add_file(stack_id, 1, 0 if both else 1, pdf, "scan_side1.pdf" if not both else "scan.pdf", max_pages=_limit(stack_id))
            if not both:
                side = 2
                _set(stack_id, step="flip", side=2, since=time.time())
                _wait_for_flip(stack_id)
        if side == 2 and not both:
            _set(stack_id, step="scanning", side=2)
            pdf = devices.scan_feeder(stack_id, 2, False)
            stacks.add_file(stack_id, 1, 2, pdf, "scan_side2.pdf", max_pages=_limit(stack_id))
        stacks.start(stack_id)
        with _LOCK:
            _STATE.pop(stack_id, None)
    except (devices.DeviceError, stacks.StackError) as e:
        _set(stack_id, step="error", message=str(e))
    except Exception as e:  # noqa: BLE001
        _set(stack_id, step="error", message=f"Scanning stopped: {e}")
    finally:
        db.close()


def _limit(stack_id: int) -> int:
    """A real feeder holds 50 sheets; a generated test stack can be bigger."""
    return 600 if stack_id in devices._DEMO_STACKS else stacks.MAX_PAGES_PER_FILE


def _wait_for_flip(stack_id: int) -> None:
    ev = _GO[stack_id]
    since = time.time()
    seen_empty = False
    while not ev.is_set():
        if time.time() - since > FLIP_TIMEOUT:
            raise devices.DeviceError("The stack wasn't put back in the feeder. Press Try again when it's in.")
        ready = devices.feeder_ready(stack_id, since)
        if ready is False:
            seen_empty = True
        # paper back in the feeder after it was empty (or the demo scanner says so)
        if ready and (stack_id in devices._DEMO_STACKS or config.get_settings().scanner_device == devices.DEMO_SCANNER):
            return
        if ready and seen_empty:
            time.sleep(1.5)  # let the stack settle in the feeder
            return
        ev.wait(0.7)
