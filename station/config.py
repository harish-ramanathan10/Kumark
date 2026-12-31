"""Kumark settings.

Settings live in data/settings.json (edited on the Settings screen).
The Gemini API key lives only in the .env file next to README.md.
"""
from __future__ import annotations

import json
import os
import threading
from dataclasses import asdict, dataclass, fields
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.environ.get("KUMARK_DATA", ROOT / "data"))
WEB = ROOT / "web"
VERSION = "3.6.1"


def dirs() -> dict[str, Path]:
    return {
        "uploads": DATA / "uploads",
        "pages": DATA / "pages",
        "corrections": DATA / "corrections",
        "exports": DATA / "exports",
    }


def _load_env_file() -> None:
    env_path = ROOT / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_load_env_file()


@dataclass
class Settings:
    centre_name: str = ""  # set when the first account is created
    tutor_name: str = ""
    # "gemini" grades with Google Gemini. "demo" only grades Kumark's own
    # sample worksheets (so the app can be tried without a key).
    ai_provider: str = "gemini"
    gemini_model: str = "gemini-3.5-flash"
    ai_parallel: int = 8  # pages read at the same time; Kumark slows down by itself if Google asks it to
    pages_per_request: int = 1  # pages sent in one Gemini request: one gives each page the model's full attention
    review_threshold: float = 0.8  # questions the AI is less sure about go to Review
    read_dpi: int = 200  # pages are read at the scanner's own resolution: no detail lost
    extra_instructions: str = ""  # added to the grading prompt (centre rules)
    # Corrections PDF: put a tick over correct questions too (only matters on
    # pages that are not fully correct; a fully correct page always gets one
    # large tick).
    overlay_correct: bool = False
    scanner_device: str = ""  # WIA device id, or "demo"; empty means upload PDFs instead
    printer_name: str = ""  # Windows printer; empty means open a print file instead
    test_options: str = ""  # the last test stack's settings (JSON), used by the demo scanner too
    lan_access: bool = False  # let other computers on the same private network open Kumark
    manual_minutes_per_page: float = 2.0  # time study baseline for "time saved"
    # Stacks: how the scanner and printer handle two-sided worksheets.
    scanner_mode: str = "one_side"  # "one_side" (scan, turn the stack over, scan again) or "both_sides"
    print_mode: str = "duplex"  # "duplex" (automatic double-sided) or "simplex" (one side at a time)
    # Learned by the printer setup test (Settings > Scanner and printer). The
    # print file holds two pages per sheet: the first goes on the face that was
    # up when scanned, the second on the face that was down, for a stack loaded
    # with its first sheet on top and the scanned-up faces facing down.
    setup_done: bool = False
    scan_second_pass_reversed: bool = True  # used only when sheet numbers can't decide
    print_reverse: bool = False  # this printer needs the sheets in reverse order
    print_swap_faces: bool = False  # this printer puts the first page of each sheet on the face facing up
    print_rotate_first: bool = False  # turn the first page of each sheet 180 degrees
    print_rotate_second: bool = False  # turn the second page of each sheet 180 degrees
    print_simplex_second_reverse: bool = False  # one side at a time: the turned stack comes back in reverse
    offset_first_x_mm: float = 0.0
    offset_first_y_mm: float = 0.0
    offset_second_x_mm: float = 0.0
    offset_second_y_mm: float = 0.0
    # How staff last loaded a stack: "first" or "last" sheet on top, name side "down" or "up".
    load_top: str = "first"
    load_face: str = "down"

    @property
    def gemini_api_key(self) -> str:
        return os.environ.get("GEMINI_API_KEY", "").strip()


CHOICES = {"scanner_mode": ("one_side", "both_sides"), "print_mode": ("duplex", "simplex"), "ai_provider": ("gemini", "demo"),
           "load_top": ("first", "last"), "load_face": ("down", "up")}
_lock = threading.RLock()
_settings: Settings | None = None


def settings_file() -> Path:
    return DATA / "settings.json"


def ensure_dirs() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    for d in dirs().values():
        d.mkdir(parents=True, exist_ok=True)


def get_settings() -> Settings:
    global _settings
    with _lock:
        if _settings is None:
            ensure_dirs()
            s = Settings()
            if settings_file().exists():
                try:
                    saved = json.loads(settings_file().read_text(encoding="utf-8"))
                    names = {f.name for f in fields(Settings)}
                    for k, v in saved.items():
                        if k in names:
                            setattr(s, k, v)
                except (json.JSONDecodeError, OSError):
                    pass
            _settings = s
        return _settings


SCAN_TYPES = {  # how the scanner's feeder handles the two sides of a sheet
    "both": {"scanner_mode": "both_sides"},                                           # both sides in one pass
    "flip_reversed": {"scanner_mode": "one_side", "scan_second_pass_reversed": True},  # one side, flip: backs come out last-first
    "flip_same": {"scanner_mode": "one_side", "scan_second_pass_reversed": False},     # one side, flip: backs come out first-first
}


def scan_type(s: "Settings") -> str:
    if s.scanner_mode == "both_sides":
        return "both"
    return "flip_reversed" if s.scan_second_pass_reversed else "flip_same"


SIDE_OFFSETS = ("offset_a_x_mm", "offset_a_y_mm", "offset_b_x_mm", "offset_b_y_mm")


def side_slot(s, side: str) -> str:
    """The print slot that carries a sheet's side A or B marks: first, unless this printer swaps the faces."""
    return ("second" if s.print_swap_faces else "first") if side == "a" else ("first" if s.print_swap_faces else "second")


def update_settings(changes: dict) -> Settings:
    s = get_settings()
    side = {k: changes[k] for k in SIDE_OFFSETS if k in changes}
    if side:  # the mark shift by sheet side, as staff see it: stored on the print slot that side uses
        changes = {k: v for k, v in changes.items() if k not in SIDE_OFFSETS}
        swap = changes.get("print_swap_faces", s.print_swap_faces)
        swap = swap if isinstance(swap, bool) else str(swap).lower() in ("1", "true", "yes", "on")
        for k, v in side.items():
            sd, axis = k[7], k[9]
            slot = ("second" if swap else "first") if sd == "a" else ("first" if swap else "second")
            try:
                changes[f"offset_{slot}_{axis}_mm"] = float(v)
            except (TypeError, ValueError):
                raise ValueError("Enter the shift in millimetres, such as 1.5 or -2") from None
    if "scan_type" in changes:
        changes = dict(changes)
        t = str(changes.pop("scan_type"))
        if t not in SCAN_TYPES:
            raise ValueError(f"'{t}' isn't a valid choice")
        changes.update(SCAN_TYPES[t])
    types = {f.name: type(getattr(s, f.name)) for f in fields(Settings)}
    with _lock:
        for k, v in changes.items():
            if k not in types:
                continue
            t = types[k]
            if k in CHOICES and str(v) not in CHOICES[k]:
                raise ValueError(f"'{v}' isn't a valid choice")
            if t is bool:
                v = v if isinstance(v, bool) else str(v).lower() in ("1", "true", "yes", "on")
            elif t is float:
                v = float(v)
                if k.startswith("offset_"):
                    v = max(-20.0, min(20.0, round(v, 1)))
            elif t is int:
                v = int(v)
            else:
                v = str(v)
            setattr(s, k, v)
        settings_file().write_text(json.dumps(asdict(s), indent=2), encoding="utf-8")
    return s


def save_api_key(key: str) -> None:
    env = ROOT / ".env"
    lines = env.read_text(encoding="utf-8").splitlines() if env.exists() else []
    lines = [l for l in lines if not l.strip().startswith("GEMINI_API_KEY=")]
    if key:
        lines.append(f"GEMINI_API_KEY={key}")
    env.write_text("\n".join(lines) + "\n", encoding="utf-8")
    os.environ["GEMINI_API_KEY"] = key


def public_settings() -> dict:
    s = get_settings()
    d = asdict(s)
    k = s.gemini_api_key
    d["gemini_key_set"] = bool(k)
    d["gemini_key_hint"] = f"…{k[-4:]}" if len(k) > 8 else ""
    d["version"] = VERSION
    d["scan_type"] = scan_type(s)
    for side in ("a", "b"):
        for axis in ("x", "y"):
            d[f"offset_{side}_{axis}_mm"] = getattr(s, f"offset_{side_slot(s, side)}_{axis}_mm")
    return d


def reset_for_tests(data_dir: Path) -> None:
    global DATA, _settings
    DATA = data_dir
    _settings = None
