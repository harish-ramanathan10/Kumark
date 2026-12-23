"""Scanner and printer access for the Brother DCP-L2550DW.

Real mode (Windows):
  * scanning uses NAPS2's command line (NAPS2.Console.exe) over WIA or TWAIN
  * printing uses SumatraPDF's command line at 100% scale ("noscale")
Simulated mode fakes both, so the flow can be tried with no printer attached.

The scanner and printer are one machine, so a single lock makes sure Kumark
never scans and prints at the same time.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

from . import config, samples

device_lock = threading.Lock()
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp"}
NO_WINDOW = 0x08000000 if sys.platform == "win32" else 0


class DeviceError(RuntimeError):
    """A problem the tutor can fix (feeder empty, cable unplugged, ...)."""


def _run(cmd: list[str], timeout: int) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, creationflags=NO_WINDOW)
    except FileNotFoundError as e:
        raise DeviceError(f"Program not found: {cmd[0]}. Check the path on the Devices screen.") from e
    except subprocess.TimeoutExpired as e:
        raise DeviceError("The device did not respond in time. Check the USB cable and that the printer is on.") from e


def _images_in(folder: Path) -> list[Path]:
    return sorted([p for p in folder.iterdir() if p.suffix.lower() in IMAGE_EXT], key=lambda p: (p.stat().st_mtime, p.name))


# ---------------------------------------------------------------- scanning
def scan_feeder(out_dir: Path, expected_sheet_ids: list[str] | None = None) -> list[Path]:
    """Scan everything in the document feeder into out_dir; returns page images in feed order."""
    s = config.get_settings()
    out_dir.mkdir(parents=True, exist_ok=True)
    with device_lock:
        if s.device_mode == "simulated":
            ids = expected_sheet_ids or []
            # Backs come out in reverse order in the simulation, to prove that
            # Kumark pairs pages by content rather than by position.
            if ids and ids[0].endswith("-b"):
                ids = list(reversed(ids))
            time.sleep(0.4 * max(1, len(ids)) / 4)
            return samples.simulate_scan(ids, out_dir, seed=int(time.time()) % 100000)
        return _scan_naps2(out_dir, s)


def _scan_naps2(out_dir: Path, s: config.Settings) -> list[Path]:
    exe = s.naps2_path
    if not Path(exe).exists() and not shutil.which(exe):
        raise DeviceError("NAPS2 is not installed (or the path is wrong). Install it from naps2.com, then check Devices > NAPS2 path.")
    pattern = str(out_dir / "page_$(nnnn).png")
    cmd = [
        exe, "--noprofile",
        "--driver", s.scanner_driver,
        "--device", s.scanner_device,
        "--source", "feeder",
        "--dpi", str(s.scan_dpi),
        "--bitdepth", s.scan_mode,
        "-o", pattern, "-f", "-v",
    ]
    result = _run(cmd, timeout=600)
    pages = _images_in(out_dir)
    if not pages:
        detail = (result.stderr or result.stdout or "").strip().splitlines()[-1:] or [""]
        raise DeviceError(f"No pages came through. Is the feeder loaded and the printer on? {detail[0]}".strip())
    return pages


def list_scanners() -> list[str]:
    s = config.get_settings()
    if s.device_mode == "simulated":
        return ["Simulated DCP-L2550DW"]
    result = _run([s.naps2_path, "--listdevices", "--driver", s.scanner_driver], timeout=60)
    return [line.strip() for line in result.stdout.splitlines() if line.strip()]


# ---------------------------------------------------------------- printing
def print_pdf(pdf: Path, duplex: bool) -> str:
    s = config.get_settings()
    with device_lock:
        if s.device_mode == "simulated":
            dest = config.DIRS["prints"] / f"SIMULATED_PRINTED_{pdf.name}"
            shutil.copyfile(pdf, dest)
            time.sleep(0.5)
            return f"simulated: saved {dest.name}"
        exe = s.sumatra_path
        if not Path(exe).exists() and not shutil.which(exe):
            raise DeviceError("SumatraPDF is not installed (or the path is wrong). Install it, then check Devices > SumatraPDF path.")
        # "noscale" is essential: any fit/shrink would move the marks off the answers.
        settings = "noscale," + (s.duplex_edge if duplex else "simplex")
        cmd = [exe, "-print-to", s.printer_name, "-print-settings", settings, "-silent", str(pdf)]
        result = _run(cmd, timeout=180)
        if result.returncode != 0:
            raise DeviceError(f"Printing failed (code {result.returncode}). Is '{s.printer_name}' the exact printer name in Windows?")
        return "sent to printer"


def list_printers() -> list[str]:
    if sys.platform != "win32":
        return []
    result = _run(["powershell", "-NoProfile", "-Command", "Get-Printer | Select-Object -ExpandProperty Name"], timeout=30)
    return [line.strip() for line in result.stdout.splitlines() if line.strip()]


def status() -> dict:
    s = config.get_settings()
    info = {"mode": s.device_mode, "printer_name": s.printer_name, "busy": device_lock.locked()}
    if s.device_mode == "simulated":
        info.update(ok=True, message="Simulated printer and scanner (no hardware needed)")
        return info
    problems = []
    if not Path(s.naps2_path).exists():
        problems.append("NAPS2 not found")
    if not Path(s.sumatra_path).exists():
        problems.append("SumatraPDF not found")
    try:
        printers = list_printers()
        if printers and s.printer_name not in printers:
            problems.append(f"Printer '{s.printer_name}' not in Windows printers")
        info["printers"] = printers
    except DeviceError as e:
        problems.append(str(e))
    info.update(ok=not problems, message="; ".join(problems) or "Ready")
    return info
