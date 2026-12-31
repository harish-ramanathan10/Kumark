"""The scanner and printer plugged into this laptop.

Scanning goes first through the Windows scanning service the Windows Scan app
uses (winscan.ps1), which reads from the drivers Windows installs by itself as
well as the makers' own. If that route can't reach the scanner, Kumark falls
back to Windows Image Acquisition (WIA). Both come with Windows and work over
USB or Wi-Fi. Printing goes through the
Windows print system to any installed printer, at actual size, two-sided when
asked. Both need the pywin32 package (installed by setup.bat).

In demo mode there is also a "Demo scanner" that scans a generated test stack
from your students and a "Demo printer" that saves what it would print, so the
whole flow can be tried, and tested, without the hardware.
"""
from __future__ import annotations

import io
import re
import sys
import time
from pathlib import Path

from . import config

DEMO_SCANNER = "demo"
DEMO_PRINTER = "Demo printer"

# WIA constants
_NOT_SCANNERS = (2, 3)  # cameras, video. Scanners report 1, or 65535 from drivers Windows installs itself
_DOC_HANDLING_CAPS = 3086
_DOC_HANDLING_STATUS = 3087
_DOC_HANDLING_SELECT = 3088
_PAGES = 3096
_FEEDER, _DUPLEX, _FEED_READY = 1, 4, 1
_XRES, _YRES, _INTENT = 6147, 6148, 6146
_GRAYSCALE = 2
_PNG = "{B96B3CAF-0728-11D3-9D7B-0000F81EF32E}"
_BMP = "{B96B3CAB-0728-11D3-9D7B-0000F81EF32E}"
_JPEG = "{B96B3CAE-0728-11D3-9D7B-0000F81EF32E}"
_TIFF = "{B96B3CB1-0728-11D3-9D7B-0000F81EF32E}"
_ITEM_NAME, _FULL_ITEM_NAME, _ITEM_CATEGORY = 4098, 4099, 4125
_CAT_FEEDER = "{FE131934-F84C-42AD-8DA4-6129CDDD7288}"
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
            found = []
            for i in range(1, dm.DeviceInfos.Count + 1):
                try:  # one scanner that doesn't answer (asleep, off the network) mustn't hide the others
                    info = dm.DeviceInfos.Item(i)
                    if int(info.Type) in _NOT_SCANNERS:
                        continue
                    name = _info(info, "Name") or _info(info, "Description") or "Scanner"
                    via = _connection(_info(info, "Port"))
                    found.append({"id": str(info.DeviceID), "name": f"{name} ({via})" if via else name, "via": via})
                except Exception:  # noqa: BLE001
                    continue
            found.sort(key=lambda d: {"USB": 0, "": 1}.get(d.pop("via"), 2))  # cable first
            out += found
        except Exception:  # noqa: BLE001  (a broken driver must not break the settings page)
            pass
    return out


def _info(info, name: str) -> str:
    try:
        return str(info.Properties(name).Value or "").strip()
    except Exception:  # noqa: BLE001
        return ""


def _connection(port: str) -> str:
    """"USB" or "Wi-Fi" from the port Windows reports for a scanner, or "" if it doesn't say."""
    p = (port or "").lower()
    if "usb" in p:
        return "USB"
    if any(k in p for k in ("wsd", "http", "tcp", "ip_", "net", "escl")) or re.search(r"\d+\.\d+\.\d+\.\d+", p):
        return "Wi-Fi"
    return ""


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
    pythoncom.CoInitialize()
    pages = _scan_like_windows_scan(s.scanner_device, both_sides)
    if pages is not None:
        return images_to_pdf(pages)
    if _windows_own_usb_driver(s.scanner_device):
        raise DeviceError(_BROKEN_DRIVER)  # WIA would feed the stack and never hand back a page
    return _scan_wia(s.scanner_device, both_sides)


_BROKEN_DRIVER = ("Windows 11 has swapped this printer's scanner driver for its own USB one, which can't pass scans to "
                  "apps (a known Windows problem). Fix it once by installing the maker's scanner driver (see Scanner "
                  "help in the README), or use Upload PDFs for now.")


def _windows_own_usb_driver(device_id: str) -> bool:
    """Windows 11's built-in eSCL-over-USB scanner driver: WIA can't read a feeder scan from it."""
    info = _wia_info(device_id)
    port = (_info(info, "Port") if info is not None else "") or device_id
    return "esclusb" in port.lower()


# ------------------------------------------------------------------ the Windows Scan route
_WINSCAN = Path(__file__).with_name("winscan.ps1")
_SCAN_TIMEOUT = 1800  # a few hundred sheets


def _powershell(args: list[str], timeout: float) -> dict | None:
    """Runs winscan.ps1 and returns its JSON answer, or None if PowerShell couldn't run it."""
    import json
    import os
    import subprocess
    import tempfile
    out = os.path.join(tempfile.mkdtemp(prefix="kumark_ws_"), "answer.json")
    cmd = ["powershell.exe", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
           "-File", str(_WINSCAN), "-Out", out, *args]
    try:
        subprocess.run(cmd, timeout=timeout, capture_output=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        with open(out, encoding="utf-8-sig") as fh:
            answer = json.load(fh)
    except Exception:  # noqa: BLE001  (no PowerShell, timed out, or no answer)
        return None
    return answer if isinstance(answer, dict) else None


def _scan_like_windows_scan(device_id: str, both_sides: bool) -> list[bytes] | None:
    """Every page in the feeder, or None when this route can't reach the scanner (then WIA tries)."""
    import os
    import tempfile
    info = _wia_info(device_id)
    pnp = _info(info, "PnP ID String") if info is not None else ""
    name = _info(info, "Name") if info is not None else ""
    folder = tempfile.mkdtemp(prefix="kumark_scan_")
    answer = _powershell(["-Action", "scan", "-Pnp", pnp or "none", "-Name", name or "none", "-Folder", folder,
                          "-Duplex", "1" if both_sides else "0", "-Dpi", "200"], _SCAN_TIMEOUT)
    if not answer or not answer.get("found"):
        return None
    if answer.get("nofeeder"):
        raise DeviceError("This scanner has no document feeder")
    # the pages it saved, in scan order: drivers often end a feeder run with an error after the last page
    paths = [f for f in (answer.get("files") or []) if isinstance(f, str)]
    try:
        paths += [os.path.join(folder, n) for n in os.listdir(folder) if os.path.join(folder, n) not in paths]
    except OSError:
        pass
    paths = sorted({p for p in paths if os.path.isfile(p)}, key=lambda p: (os.path.getmtime(p), _natural(p)))
    if not paths and answer.get("error"):
        if _hresult(answer.get("hresult")) in _PAPER_EMPTY:
            raise DeviceError("The feeder is empty")
        return None  # let WIA try before giving up
    pages = []
    for path in paths:
        try:
            with open(path, "rb") as fh:
                pages.append(fh.read())
        except OSError:
            continue
        try:
            os.remove(path)
        except OSError:
            pass
    if not pages:
        raise DeviceError("The feeder is empty")
    return pages


def _natural(path: str) -> list:
    """Sort key that puts "Scan (2)" before "Scan (10)"."""
    import os
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", os.path.basename(path))]


def _hresult(v) -> int:
    try:
        v = int(v)
    except (TypeError, ValueError):
        return 0
    return v - (1 << 32) if v >= (1 << 31) else v


# ------------------------------------------------------------------ the WIA route
_STALL = 120  # seconds without a page before Kumark stops waiting on the driver
_STUCK = ("The scanner fed the paper but Windows never passed the scan to Kumark. Install the maker's scanner driver "
          "(see Scanner help in the README), or use Upload PDFs for now.")


def _scan_wia(device_id: str, both_sides: bool) -> bytes:
    """Runs the WIA scan on its own thread, so a driver that never answers can't freeze Kumark."""
    import threading
    state = {"pdf": None, "error": None, "last": time.time()}

    def work():
        try:
            import pythoncom
            pythoncom.CoInitialize()
            state["pdf"] = _scan_wia_now(device_id, both_sides, lambda: state.__setitem__("last", time.time()))
        except BaseException as e:  # noqa: BLE001  (handed to the caller)
            state["error"] = e

    t = threading.Thread(target=work, daemon=True, name="kumark-wia-scan")
    t.start()
    while t.is_alive():
        t.join(0.2)
        if t.is_alive() and time.time() - state["last"] > _STALL:
            raise DeviceError(_STUCK)
    if state["error"] is not None:
        raise state["error"]
    return state["pdf"]


def _scan_wia_now(device_id: str, both_sides: bool, progress) -> bytes:
    import pywintypes
    import win32com.client
    dev = _connect(device_id)
    caps = _prop(dev.Properties, _DOC_HANDLING_CAPS)
    if caps is not None and not (int(caps) & _FEEDER):
        raise DeviceError("This scanner has no document feeder")
    select = _FEEDER | (_DUPLEX if both_sides and caps is not None and int(caps) & _DUPLEX else 0)
    item = _feeder_item(dev)
    # older drivers keep feeder settings on the scanner, newer ones on its feeder item: set both
    for props in (dev.Properties, item.Properties):
        _set(props, _DOC_HANDLING_SELECT, select)
        _set(props, _PAGES, 1)  # one page per transfer, or some drivers feed the whole stack at once
    for pid, v in ((_INTENT, _GRAYSCALE), (_XRES, 200), (_YRES, 200)):
        _set(item.Properties, pid, v)
    fmt = _format(item)
    images = []
    while True:
        try:
            data = _transfer(item, fmt, win32com.client)
        except pywintypes.com_error as e:
            code = _code(e)
            if code in _PAPER_EMPTY:
                break
            if code in _NO_DEVICE:
                raise DeviceError("The scanner isn't answering. Check that it's on and connected.") from e
            if images:
                break  # most drivers end a feeder run with an error once the last page is through
            raise DeviceError(f"The scanner stopped: {e}") from e
        except Exception as e:  # noqa: BLE001  a driver that answers in a way Windows doesn't expect
            if images:
                break
            raise DeviceError(f"Windows couldn't get the scan from the scanner ({e}). Use Upload PDFs for now.") from e
        if data is None:
            if images:
                break  # nothing more came through
            raise DeviceError("The scanner fed the paper but Windows didn't pass the scan to Kumark. "
                              "Install the scanner maker's full driver package, or use Upload PDFs for now.")
        images.append(data)
        progress()
    if not images:
        raise DeviceError("The feeder is empty")
    return images_to_pdf(images)


def _items(dev) -> list:
    coll = dev.Items
    try:
        n = int(coll.Count)
    except Exception:  # noqa: BLE001
        n = 1
    out = []
    for i in range(1, n + 1):
        try:
            out.append(coll(i) if callable(coll) else coll.Item(i))
        except Exception:  # noqa: BLE001
            pass
    return out


def _feeder_item(dev):
    """The scanner's feeder item. Newer drivers list the glass and the feeder as separate
    items, and scanning from the glass item feeds nothing back."""
    items = _items(dev)
    if not items:
        raise DeviceError("The scanner has nothing to scan from. Reinstall its driver.")
    for it in items:
        if str(_prop(it.Properties, _ITEM_CATEGORY) or "").upper() == _CAT_FEEDER:
            return it
    for it in items:
        name = f"{_prop(it.Properties, _ITEM_NAME) or ''} {_prop(it.Properties, _FULL_ITEM_NAME) or ''}".lower()
        if "feed" in name or "adf" in name:
            return it
    return items[0]


def _format(item) -> str:
    """An image format the driver offers: PNG, else BMP (nearly every driver), else whatever it has."""
    try:
        offered = [str(f).upper() for f in item.Formats]
    except Exception:  # noqa: BLE001
        offered = []
    for f in (_PNG, _BMP, _TIFF, _JPEG):
        if not offered or f.upper() in offered:
            return f
    return offered[0]


def _transfer(item, fmt: str, client) -> bytes | None:
    """One page from the feeder, or None if the driver handed back nothing."""
    f = item.Transfer(fmt)
    if f is None:  # some drivers only hand the image over through Windows' own transfer route
        f = client.Dispatch("WIA.CommonDialog").ShowTransfer(item, fmt, False)
    if f is None:
        return None
    try:
        data = f.FileData.BinaryData
        if data:
            return bytes(data)
    except Exception:  # noqa: BLE001
        pass
    import os
    import tempfile
    path = os.path.join(tempfile.mkdtemp(prefix="kumark_scan_"), "page." + (str(getattr(f, "FileExtension", "") or "bmp")))
    f.SaveFile(path)
    with open(path, "rb") as fh:
        return fh.read()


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
    """The scanned pages as one PDF. Some drivers leave a page file without its end marker ("image file is
    truncated"): the picture is all there, so it is read anyway. An empty file is left out."""
    from PIL import Image, ImageFile
    pages = []
    before, ImageFile.LOAD_TRUNCATED_IMAGES = ImageFile.LOAD_TRUNCATED_IMAGES, True
    try:
        for b in images:
            if not b:
                continue
            try:
                im = Image.open(io.BytesIO(b))
                im.load()
            except Exception:  # noqa: BLE001  (not an image at all)
                continue
            pages.append(im.convert("L"))
    finally:
        ImageFile.LOAD_TRUNCATED_IMAGES = before
    if not pages:
        raise DeviceError("The scanner sent pages Kumark couldn't read. Scan the stack again, or use Upload PDFs.")
    buf = io.BytesIO()
    pages[0].save(buf, "PDF", save_all=True, append_images=pages[1:], resolution=dpi)
    return buf.getvalue()


def _wia_info(device_id: str):
    import win32com.client
    try:
        dm = win32com.client.Dispatch("WIA.DeviceManager")
        for i in range(1, dm.DeviceInfos.Count + 1):
            try:
                info = dm.DeviceInfos.Item(i)
                if info.DeviceID == device_id:
                    return info
            except Exception:  # noqa: BLE001
                continue
    except Exception:  # noqa: BLE001
        pass
    return None


def _connect(device_id: str):
    info = _wia_info(device_id)
    if info is None:
        raise DeviceError("The scanner isn't connected. Check its cable or Wi-Fi, then try again.")
    return info.Connect()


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


_DM_PAPERSIZE = 0x0002
_DM_COLOR = 0x0800
_DMCOLOR_COLOR = 2
_DC_COLORDEVICE = 32


def _colour_printer(printer: str, port: str) -> bool:
    """Whether the printer prints colour, as its driver says."""
    try:
        import win32print
        return bool(win32print.DeviceCapabilities(printer, port, _DC_COLORDEVICE))
    except Exception:  # noqa: BLE001  (unknown: black marks are always readable)
        return False


def _page_image(page, colour: bool):
    """A page of marks at 300 dpi, ready to print. In red on a colour printer; on a black-and-white one the red
    would come out pale grey, so the marks are made solid black instead."""
    if colour:
        return page.render(scale=300 / 72).to_pil().convert("RGB")
    grey = page.render(scale=300 / 72, grayscale=True).to_pil().convert("L")
    # red turns mid-grey: everything that isn't paper becomes black, keeping soft edges
    return grey.point([0 if v < 200 else round((v - 200) * 255 / 55) for v in range(256)]).convert("RGB")
# Windows paper codes and sizes in points: Letter, Legal, A4, A5, JIS B5, Executive
_PAPERS = {1: (612, 792), 5: (612, 1008), 9: (595.3, 841.9), 11: (419.5, 595.3), 13: (515.9, 728.5), 7: (522, 756)}


def _paper_code(path: Path) -> int | None:
    """The Windows paper code for the PDF's page size (Letter, Legal, A4, A5, B5 or Executive), or None."""
    try:
        import pypdfium2 as pdfium
        w, h = pdfium.PdfDocument(str(path))[0].get_size()
    except Exception:  # noqa: BLE001
        return None
    w, h = min(w, h), max(w, h)
    code, (pw, ph) = min(_PAPERS.items(), key=lambda kv: abs(kv[1][0] - w) + abs(kv[1][1] - h))
    return code if abs(pw - w) <= 12 and abs(ph - h) <= 12 else None  # within about 4 mm


def _print_windows(path: Path, printer: str, duplex: bool) -> int:
    import pypdfium2 as pdfium
    import win32con
    import win32gui
    import win32print
    from PIL import ImageWin
    h = win32print.OpenPrinter(printer)
    try:
        info = win32print.GetPrinter(h, 2)
    finally:
        win32print.ClosePrinter(h)
    dm = info["pDevMode"]
    colour = _colour_printer(printer, info.get("pPortName") or "")
    if colour:  # the marks are red, like an instructor's pen
        dm.Color = _DMCOLOR_COLOR
        dm.Fields |= _DM_COLOR
    dm.Duplex = win32con.DMDUP_VERTICAL if duplex else win32con.DMDUP_SIMPLEX  # long edge
    dm.Fields |= win32con.DM_DUPLEX
    paper = _paper_code(path)
    if paper:  # tell the driver the real paper size: a driver left on A4 makes Brothers stop with "Size Error 2-sided"
        dm.PaperSize = paper
        dm.Fields |= _DM_PAPERSIZE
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
            img = _page_image(page, colour)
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
