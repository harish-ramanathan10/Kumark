"""Scan stack: drive the scanner, then start reading by itself.

Pressing Scan stack makes a stack and scans everything in the feeder. With a
one-sided scanner Kumark then waits for the stack to go back in, turned over,
and scans the other side as soon as the feeder has paper again (or when Scan
now is pressed, for scanners that can't tell). Then reading starts.
"""
from __future__ import annotations

import threading
import time

from . import config, devices, samples, stacks, students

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


def start(account_id: int | None) -> dict:
    if not devices.scanner_ready():
        raise devices.DeviceError("Choose a scanner in Settings first")
    with _LOCK:
        if any(s.get("step") in ("scanning", "flip") for s in _STATE.values()):
            raise devices.DeviceError("The scanner is already scanning a stack")
    st = stacks.create(account_id)
    sid = st["id"]
    if config.get_settings().scanner_device == devices.DEMO_SCANNER:
        roster = students.list_all()
        if not roster:
            stacks.delete(sid)
            raise devices.DeviceError("Add some students first")
        where = stacks._expected(0, roster)
        roster = [{**s, "level": where[s["id"]][0], "next_sheet": where[s["id"]][1]} if where.get(s["id"]) else s for s in roster]
        files, _ = samples.test_stack(roster, {**samples.SCRAMBLE["some"], "count": min(4, len(roster)), "sheets_max": 4}, st["scanner_mode"])
        devices.demo_load(sid, files)
    _GO[sid] = threading.Event()
    _set(sid, step="scanning", side=1, message="")
    threading.Thread(target=_run, args=(sid,), daemon=True).start()
    return with_state(stacks.get(sid))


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
            stacks.add_file(stack_id, 1, 0 if both else 1, pdf, "scan_side1.pdf" if not both else "scan.pdf")
            if not both:
                side = 2
                _set(stack_id, step="flip", side=2, since=time.time())
                _wait_for_flip(stack_id)
        if side == 2 and not both:
            _set(stack_id, step="scanning", side=2)
            pdf = devices.scan_feeder(stack_id, 2, False)
            stacks.add_file(stack_id, 1, 2, pdf, "scan_side2.pdf")
        stacks.start(stack_id)
        with _LOCK:
            _STATE.pop(stack_id, None)
    except (devices.DeviceError, stacks.StackError) as e:
        _set(stack_id, step="error", message=str(e))
    except Exception as e:  # noqa: BLE001
        _set(stack_id, step="error", message=f"Scanning stopped: {e}")
    finally:
        db.close()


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
        if ready and config.get_settings().scanner_device == devices.DEMO_SCANNER:
            return
        if ready and seen_empty:
            time.sleep(1.5)  # let the stack settle in the feeder
            return
        ev.wait(0.7)
