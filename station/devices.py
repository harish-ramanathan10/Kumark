"""The scanner and printer plugged into this laptop.

Scanning uses Windows Image Acquisition (WIA), which comes with Windows and
works with most printer-scanners over USB or Wi-Fi. Printing goes through the
Windows print system to any installed printer, at actual size, two-sided when
asked. Both need the pywin32 package (installed by setup.bat).

In demo mode there is also a "Demo scanner" that scans a generated test stack
from your students and a "Demo printer" that saves what it would print, so the
whole flow can be tried, and tested, without the hardware.
"""
from __future__ import annotations

import io
import sys
import time
from pathlib import Path

from . import config

DEMO_SCANNER = "demo"
DEMO_PRINTER = "Demo printer"

# WIA constants
_SCANNER_TYPE = 1
_DOC_HANDLING_CAPS = 3086
_DOC_HANDLING_STATUS = 3087
_DOC_HANDLING_SELECT = 3088
_PAGES = 3096
_FEEDER, _DUPLEX, _FEED_READY = 1, 4, 1
_XRES, _YRES, _INTENT = 6147, 6148, 6146
_GRAYSCALE = 2
_PNG = "{B96B3CAF-0728-11D3-9D7B-0000F81EF32E}"
_PAPER_EMPTY = (-2145320957, 0x80210003)
_NO_DEVICE = (-2145320954, 0x80210006, -2145320948, 0x8021000C)


class DeviceError(Exception):
    pass


def windows() -> bool:
    if sys.platform != "win32":
        return False
    try:
        import win32com.client  # noqa: F401
        import win32print  # noqa: F401
        return True
    except ImportError:
        return False


def demo() -> bool:
    return config.get_settings().ai_provider == "demo"


# ------------------------------------------------------------------ finding devices
def scanners() -> list[dict]:
    out = [{"id": DEMO_SCANNER, "name": "Demo scanner"}] if demo() else []
    if windows():
        try:
            import pythoncom
            import win32com.client
            pythoncom.CoInitialize()
            dm = win32com.client.Dispatch("WIA.DeviceManager")
            for i in range(1, dm.DeviceInfos.Count + 1):
                info = dm.DeviceInfos.Item(i)
                if info.Type == _SCANNER_TYPE:
                    out.append({"id": info.DeviceID, "name": str(info.Properties("Name").Value)})
        except Exception:  # noqa: BLE001  (a broken driver must not break the settings page)
            pass
    return out


def printers() -> list[str]:
    out = [DEMO_PRINTER] if demo() else []
    if windows():
        try:
            import win32print
            flags = win32print.PRINTER_ENUM_LOCAL | win32print.PRINTER_ENUM_CONNECTIONS
            names = [p[2] for p in win32print.EnumPrinters(flags)]
            skip = ("Microsoft Print to PDF", "Microsoft XPS Document Writer", "OneNote", "Fax")
            out += [n for n in names if not any(n.startswith(s) for s in skip)]
        except Exception:  # noqa: BLE001
            pass
    return out


def default_printer() -> str:
    if windows():
        try:
            import win32print
            return win32print.GetDefaultPrinter()
        except Exception:  # noqa: BLE001
            return ""
    return ""


def scanner_ready() -> bool:
    """A scanner is chosen and usable, so Scan stack drives it directly."""
    s = config.get_settings()
    if not s.scanner_device:
        return False
    if s.scanner_device == DEMO_SCANNER:
        return demo()
    return windows()


def printer_ready() -> bool:
    s = config.get_settings()
    if not s.printer_name:
        return False
    if s.printer_name == DEMO_PRINTER:
        return demo()
    return windows()


# ------------------------------------------------------------------ scanning
_DEMO_STACKS: dict[int, dict] = {}


def demo_load(stack_id: int, files: list[tuple[int, int, bytes]]) -> None:
    """What the demo scanner will 'find' in its feeder for this stack."""
    _DEMO_STACKS[stack_id] = {pass_no: pdf for part, pass_no, pdf in files if part == 1}


def scan_feeder(stack_id: int, pass_no: int, both_sides: bool) -> bytes:
    """Scan everything in the feeder and return it as one PDF."""
    s = config.get_settings()
    if stack_id in _DEMO_STACKS or s.scanner_device == DEMO_SCANNER:
        time.sleep(float(_demo_delay()))
        pdf = _DEMO_STACKS.get(stack_id, {}).get(pass_no)
        if pdf is None:
            raise DeviceError("The feeder is empty")
        return pdf
    if not windows():
        raise DeviceError("Scanning needs Windows and the pywin32 package. Run setup.bat again.")
    import pythoncom
    import pywintypes
    import win32com.client
    pythoncom.CoInitialize()
    dev = _connect(s.scanner_device)
    caps = _prop(dev.Properties, _DOC_HANDLING_CAPS)
    if caps is not None and not (int(caps) & _FEEDER):
        raise DeviceError("This scanner has no document feeder")
    select = _FEEDER | (_DUPLEX if both_sides and caps is not None and int(caps) & _DUPLEX else 0)
    _set(dev.Properties, _DOC_HANDLING_SELECT, select)
    _set(dev.Properties, _PAGES, 1)
    item = dev.Items(1)
    for pid, v in ((_INTENT, _GRAYSCALE), (_XRES, 200), (_YRES, 200)):
        _set(item.Properties, pid, v)
    images = []
    while True:
        try:
            f = item.Transfer(_PNG)
        except pywintypes.com_error as e:
            code = _code(e)
            if code in _PAPER_EMPTY:
                break
            if code in _NO_DEVICE:
                raise DeviceError("The scanner isn't answering. Check that it's on and connected.") from e
            if images:
                break  # most drivers end a feeder run with an error once the last page is through
            raise DeviceError(f"The scanner stopped: {e}") from e
        images.append(bytes(f.FileData.BinaryData))
    if not images:
        raise DeviceError("The feeder is empty")
    return images_to_pdf(images)


def feeder_ready(stack_id: int, since: float) -> bool | None:
    """True when paper is back in the feeder; None if the scanner can't tell."""
    s = config.get_settings()
    if stack_id in _DEMO_STACKS or s.scanner_device == DEMO_SCANNER:
        return time.time() - since >= float(_demo_flip())
    if not windows():
        return None
    try:
        import pythoncom
        pythoncom.CoInitialize()
        status = _prop(_connect(s.scanner_device).Properties, _DOC_HANDLING_STATUS)
    except Exception:  # noqa: BLE001
        return None
    return None if status is None else bool(int(status) & _FEED_READY)


def images_to_pdf(images: list[bytes], dpi: int = 200) -> bytes:
    from PIL import Image
    pages = [Image.open(io.BytesIO(b)).convert("L") for b in images]
    buf = io.BytesIO()
    pages[0].save(buf, "PDF", save_all=True, append_images=pages[1:], resolution=dpi)
    return buf.getvalue()


def _connect(device_id: str):
    import win32com.client
    dm = win32com.client.Dispatch("WIA.DeviceManager")
    for i in range(1, dm.DeviceInfos.Count + 1):
        info = dm.DeviceInfos.Item(i)
        if info.DeviceID == device_id:
            return info.Connect()
    raise DeviceError("The scanner isn't connected. Check its cable or Wi-Fi, then try again.")


def _prop(props, pid):
    for i in range(1, props.Count + 1):
        p = props.Item(i)
        if p.PropertyID == pid:
            return p.Value
    return None


def _set(props, pid, value) -> bool:
    for i in range(1, props.Count + 1):
        p = props.Item(i)
        if p.PropertyID == pid:
            try:
                p.Value = value
                return True
            except Exception:  # noqa: BLE001  (unsupported values are skipped, the driver default stays)
                return False
    return False


def _code(e) -> int:
    code = e.args[0] if e.args else 0
    exc = e.args[2] if len(e.args) > 2 and e.args[2] else None
    if exc and len(exc) > 5 and exc[5]:
        code = exc[5]
    return code


def _demo_delay() -> str:
    import os
    return os.environ.get("KUMARK_DEMO_SCAN_DELAY", "1.2")


def _demo_flip() -> str:
    import os
    return os.environ.get("KUMARK_DEMO_FLIP", "3")


# ------------------------------------------------------------------ printing
def print_pdfs(paths: list[Path], duplex: bool) -> int:
    """Send the files to the chosen printer, at actual size. Returns pages sent."""
    s = config.get_settings()
    if s.printer_name == DEMO_PRINTER:
        out = config.dirs()["corrections"] / "demo_printer"
        out.mkdir(parents=True, exist_ok=True)
        n = 0
        from pypdf import PdfReader
        for p in paths:
            (out / p.name).write_bytes(p.read_bytes())
            n += len(PdfReader(str(p)).pages)
        return n
    if not windows():
        raise DeviceError("Printing straight to the printer needs Windows and the pywin32 package.")
    return sum(_print_windows(p, s.printer_name, duplex) for p in paths)


def _print_windows(path: Path, printer: str, duplex: bool) -> int:
    import pypdfium2 as pdfium
    import win32con
    import win32gui
    import win32print
    from PIL import ImageWin
    h = win32print.OpenPrinter(printer)
    try:
        dm = win32print.GetPrinter(h, 2)["pDevMode"]
    finally:
        win32print.ClosePrinter(h)
    dm.Duplex = win32con.DMDUP_VERTICAL if duplex else win32con.DMDUP_SIMPLEX  # long edge
    dm.Fields |= win32con.DM_DUPLEX
    hdc = win32gui.CreateDC("WINSPOOL", printer, dm)
    if not hdc:
        raise DeviceError(f"Couldn't open the printer {printer}")
    try:
        dpi_x = win32print.GetDeviceCaps(hdc, win32con.LOGPIXELSX)
        dpi_y = win32print.GetDeviceCaps(hdc, win32con.LOGPIXELSY)
        off_x = win32print.GetDeviceCaps(hdc, win32con.PHYSICALOFFSETX)
        off_y = win32print.GetDeviceCaps(hdc, win32con.PHYSICALOFFSETY)
        doc = pdfium.PdfDocument(str(path))
        win32print.StartDoc(hdc, ("Kumark marking", None, None, 0))
        n = 0
        for page in doc:
            w_pt, h_pt = page.get_size()
            img = page.render(scale=300 / 72, grayscale=True).to_pil().convert("RGB")
            win32print.StartPage(hdc)
            # the page lands at its true size: the printer's unprintable edge is taken off
            x0, y0 = -off_x, -off_y
            ImageWin.Dib(img).draw(hdc, (x0, y0, x0 + round(w_pt / 72 * dpi_x), y0 + round(h_pt / 72 * dpi_y)))
            win32print.EndPage(hdc)
            n += 1
        win32print.EndDoc(hdc)
        return n
    finally:
        win32gui.DeleteDC(hdc)
