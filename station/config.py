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
VERSION = "2.2.0"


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
    review_threshold: float = 0.8  # questions the AI is less sure about go to Review
    page_dpi: int = 150
    extra_instructions: str = ""  # added to the grading prompt (centre rules)
    # Corrections PDF: put a tick over correct questions too (only matters on
    # pages that are not fully correct; a fully correct page always gets one
    # large tick).
    overlay_correct: bool = False
    manual_minutes_per_page: float = 2.0  # time study baseline for "time saved"

    @property
    def gemini_api_key(self) -> str:
        return os.environ.get("GEMINI_API_KEY", "").strip()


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


def update_settings(changes: dict) -> Settings:
    s = get_settings()
    types = {f.name: type(getattr(s, f.name)) for f in fields(Settings)}
    with _lock:
        for k, v in changes.items():
            if k not in types:
                continue
            t = types[k]
            if t is bool:
                v = v if isinstance(v, bool) else str(v).lower() in ("1", "true", "yes", "on")
            elif t is float:
                v = float(v)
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
    return d


def reset_for_tests(data_dir: Path) -> None:
    global DATA, _settings
    DATA = data_dir
    _settings = None
