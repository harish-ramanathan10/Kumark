"""Kumark station settings.

Settings live in data/settings.json (editable from the Devices screen).
Secrets (the Gemini API key) live in a .env file next to this repo's README
and are never written to settings.json.
"""
from __future__ import annotations

import json
import os
import threading
from dataclasses import asdict, dataclass, field, fields
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.environ.get("KUMARK_DATA", ROOT / "data"))
WEB = ROOT / "web"

DIRS = {
    "scans": DATA / "scans",
    "crops": DATA / "crops",
    "prints": DATA / "prints",
    "templates": DATA / "templates",
    "keys": DATA / "keys",
    "calibration": DATA / "calibration",
    "sim_queue": DATA / "sim_queue",
}


def _load_env_file() -> None:
    """Minimal .env loader (KEY=value lines), so no extra package is needed."""
    env_path = ROOT / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key, value = key.strip(), value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


_load_env_file()


@dataclass
class Settings:
    centre_name: str = "Clarkson Centre"
    # "real" uses NAPS2 + SumatraPDF on Windows; "simulated" fakes both so the
    # whole flow can be tried without the printer.
    device_mode: str = "simulated"
    printer_name: str = "Brother DCP-L2550DW series"
    scanner_driver: str = "wia"  # wia or twain
    scanner_device: str = "DCP-L2550DW"  # partial name match for NAPS2
    naps2_path: str = r"C:\Program Files\NAPS2\NAPS2.Console.exe"
    sumatra_path: str = r"C:\Program Files\SumatraPDF\SumatraPDF.exe"
    scan_dpi: int = 300
    scan_mode: str = "gray"
    duplex_print: bool = True
    duplex_edge: str = "duplexlong"  # duplexlong or duplexshort
    # How the stack sits in the paper tray relative to scan order. Set by the
    # week-1 paper-handling test; "same" keeps scan order, "reverse" flips it.
    print_stack_order: str = "same"
    # AI reading: "gemini", "simulated" (only for simulated sheets) or "none"
    ai_provider: str = "simulated"
    gemini_model: str = "gemini-2.5-flash"
    review_threshold: float = 0.85
    demo_mode: bool = False  # use cached AI readings only (works offline)
    mark_color_black: bool = True
    # Minutes a tutor spends marking one sheet side by hand (from the time study);
    # 0 means not measured yet.
    manual_minutes_per_sheet: float = 0.0

    @property
    def gemini_api_key(self) -> str:
        return os.environ.get("GEMINI_API_KEY", "").strip()


_lock = threading.Lock()
_settings: Settings | None = None
SETTINGS_FILE = DATA / "settings.json"


def ensure_dirs() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    for d in DIRS.values():
        d.mkdir(parents=True, exist_ok=True)


def get_settings() -> Settings:
    global _settings
    with _lock:
        if _settings is None:
            ensure_dirs()
            s = Settings()
            if SETTINGS_FILE.exists():
                try:
                    saved = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
                    names = {f.name for f in fields(Settings)}
                    for k, v in saved.items():
                        if k in names:
                            setattr(s, k, v)
                except (json.JSONDecodeError, OSError):
                    pass
            _settings = s
        return _settings


def update_settings(changes: dict) -> Settings:
    s = get_settings()
    names = {f.name: f for f in fields(Settings)}
    with _lock:
        for k, v in changes.items():
            if k not in names:
                continue
            current = getattr(s, k)
            if isinstance(current, bool):
                v = bool(v)
            elif isinstance(current, int):
                v = int(v)
            elif isinstance(current, float):
                v = float(v)
            else:
                v = str(v)
            setattr(s, k, v)
        SETTINGS_FILE.write_text(json.dumps(asdict(s), indent=2), encoding="utf-8")
    return s


def public_settings() -> dict:
    s = get_settings()
    d = asdict(s)
    d["gemini_key_set"] = bool(s.gemini_api_key)
    return d


def reset_for_tests(data_dir: Path) -> None:
    """Point the station at a fresh data folder (used by tests)."""
    global DATA, SETTINGS_FILE, _settings
    DATA = data_dir
    SETTINGS_FILE = DATA / "settings.json"
    for k in list(DIRS):
        DIRS[k] = DATA / DIRS[k].name
    _settings = None
