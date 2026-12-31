"""The Windows scanner and printer code, run against stand-ins for the Windows parts."""
import io
import sys
import types

import pytest
from PIL import Image
from station import config, devices


class ComError(Exception):
    pass


def _png():
    b = io.BytesIO()
    Image.new("L", (170, 220), 255).save(b, "PNG")
    return b.getvalue()


class Prop:
    def __init__(self, pid, value):
        self.PropertyID, self.Value = pid, value


class Props:
    def __init__(self, d):
        self.items = [Prop(k, v) for k, v in d.items()]
        self.Count = len(self.items)

    def Item(self, i):
        return self.items[i - 1]

    def get(self, pid):
        return next(p.Value for p in self.items if p.PropertyID == pid)


class Item:
    def __init__(self, pages, name="Feeder", category=devices._CAT_FEEDER, formats=None, quirk=None):
        self.left, self.quirk, self.transfers = pages, quirk, 0
        self.Formats = formats if formats is not None else [devices._BMP, devices._PNG]
        self.Properties = Props({devices._INTENT: 0, devices._XRES: 100, devices._YRES: 100, devices._ITEM_NAME: name,
                                 devices._ITEM_CATEGORY: category, devices._DOC_HANDLING_SELECT: 0, devices._PAGES: 0})

    def page(self):
        if not self.left:
            raise ComError(-2147352567, "Exception occurred.", (0, None, None, None, 0, -2145320957), None)
        self.left -= 1
        if self.quirk == "savefile_only":
            return types.SimpleNamespace(FileData=None, FileExtension="bmp", SaveFile=lambda path: open(path, "wb").write(_png()))
        return types.SimpleNamespace(FileData=types.SimpleNamespace(BinaryData=_png()))

    def Transfer(self, fmt):
        assert fmt in self.Formats or not self.Formats
        self.transfers += 1
        if self.quirk in ("dialog_only", "nothing"):
            return None
        return self.page()


class Items:
    def __init__(self, items):
        self.items, self.Count = items, len(items)

    def __call__(self, i):
        return self.items[i - 1]


class Device:
    def __init__(self, pages, caps=devices._FEEDER, flatbed_first=True, **kw):
        self.Properties = Props({devices._DOC_HANDLING_CAPS: caps, devices._DOC_HANDLING_SELECT: 2, devices._PAGES: 0,
                                 devices._DOC_HANDLING_STATUS: devices._FEED_READY})
        self.item = Item(pages, **kw)
        flatbed = Item(0, name="Flatbed", category="{FB607B1F-43F3-488B-855B-FB703EC342A6}", quirk="nothing")
        self.Items = Items([flatbed, self.item] if flatbed_first else [self.item])


@pytest.fixture()
def fake_windows(kumark, monkeypatch):
    dev = {"d": Device(3)}
    info = types.SimpleNamespace(DeviceID="brother-1", Type=1, Properties=lambda n: types.SimpleNamespace(Value="Brother DCP-L2550DW"),
                                 Connect=lambda: dev["d"])
    manager = types.SimpleNamespace(DeviceInfos=types.SimpleNamespace(Count=1, Item=lambda i: info))
    win32com = types.ModuleType("win32com")
    client = types.ModuleType("win32com.client")
    dialog = types.SimpleNamespace(ShowTransfer=lambda item, fmt, cancel: None if item.quirk == "nothing" else item.page())
    client.Dispatch = lambda name: dialog if name == "WIA.CommonDialog" else manager
    win32com.client = client
    for name, mod in {"win32com": win32com, "win32com.client": client, "pythoncom": types.SimpleNamespace(CoInitialize=lambda: None),
                      "pywintypes": types.SimpleNamespace(com_error=ComError)}.items():
        monkeypatch.setitem(sys.modules, name, mod)
    monkeypatch.setattr(devices, "windows", lambda: True)
    monkeypatch.setattr(devices, "_powershell", lambda args, timeout: None)  # never reach a real scanner from the tests
    config.update_settings({"scanner_device": "brother-1", "ai_provider": "gemini"})
    return dev


def test_lists_the_scanner(fake_windows):
    assert devices.scanners() == [{"id": "brother-1", "name": "Brother DCP-L2550DW"}]
    assert devices.scanner_ready()


def test_scans_until_the_feeder_is_empty(fake_windows):
    pdf = devices.scan_feeder(1, 1, False)
    from pypdf import PdfReader
    assert len(PdfReader(io.BytesIO(pdf)).pages) == 3
    d = fake_windows["d"]
    assert d.Properties.get(devices._DOC_HANDLING_SELECT) == devices._FEEDER and d.Properties.get(devices._PAGES) == 1
    assert d.item.Properties.get(devices._XRES) == 200 and d.item.Properties.get(devices._INTENT) == devices._GRAYSCALE
    # scanned from the feeder item, not the glass listed first, one page per transfer
    assert d.item.Properties.get(devices._DOC_HANDLING_SELECT) == devices._FEEDER and d.item.Properties.get(devices._PAGES) == 1
    assert d.Items.items[0].transfers == 0


def test_two_sided_scanner_uses_its_duplexer(fake_windows):
    fake_windows["d"] = Device(4, caps=devices._FEEDER | devices._DUPLEX)
    devices.scan_feeder(1, 0, True)
    assert fake_windows["d"].Properties.get(devices._DOC_HANDLING_SELECT) == devices._FEEDER | devices._DUPLEX


def test_empty_feeder_and_no_feeder(fake_windows):
    fake_windows["d"] = Device(0)
    with pytest.raises(devices.DeviceError, match="empty"):
        devices.scan_feeder(1, 1, False)
    fake_windows["d"] = Device(2, caps=2)  # flatbed only
    with pytest.raises(devices.DeviceError, match="no document feeder"):
        devices.scan_feeder(1, 1, False)


def test_feeder_paper_detection(fake_windows):
    assert devices.feeder_ready(1, 0) is True
    fake_windows["d"].Properties.items[3].Value = 0
    assert devices.feeder_ready(1, 0) is False


def test_prints_at_actual_size_two_sided(kumark, monkeypatch, tmp_path):
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas
    pdf = tmp_path / "marks.pdf"
    c = canvas.Canvas(str(pdf), pagesize=letter)
    c.circle(100, 100, 20); c.showPage(); c.circle(200, 200, 20); c.showPage(); c.save()
    calls = []
    dm = types.SimpleNamespace(Duplex=1, Fields=0)
    win32print = types.SimpleNamespace(
        OpenPrinter=lambda n: "h", ClosePrinter=lambda h: None, GetPrinter=lambda h, lvl: {"pDevMode": dm},
        GetDeviceCaps=lambda hdc, i: {88: 600, 90: 600, 112: 50, 113: 60}[i],
        StartDoc=lambda hdc, doc: calls.append("doc"), StartPage=lambda hdc: calls.append("page"),
        EndPage=lambda hdc: None, EndDoc=lambda hdc: calls.append("end"))
    win32con = types.SimpleNamespace(DMDUP_VERTICAL=2, DMDUP_SIMPLEX=1, DM_DUPLEX=0x1000, LOGPIXELSX=88, LOGPIXELSY=90,
                                     PHYSICALOFFSETX=112, PHYSICALOFFSETY=113)
    win32gui = types.SimpleNamespace(CreateDC=lambda kind, name, mode: 7, DeleteDC=lambda h: calls.append("del"))
    drawn = []

    class Dib:
        def __init__(self, img):
            self.size = img.size

        def draw(self, hdc, rect):
            drawn.append(rect)
    imagewin = types.SimpleNamespace(Dib=Dib)
    for name, mod in {"win32print": win32print, "win32con": win32con, "win32gui": win32gui}.items():
        monkeypatch.setitem(sys.modules, name, mod)
    import PIL
    monkeypatch.setattr(PIL, "ImageWin", imagewin, raising=False)
    monkeypatch.setitem(sys.modules, "PIL.ImageWin", imagewin)
    monkeypatch.setattr(devices, "windows", lambda: True)
    config.update_settings({"printer_name": "Brother DCP-L2550DW", "ai_provider": "gemini"})
    assert devices.printer_ready()
    assert devices.print_pdfs([pdf], duplex=True) == 2
    assert dm.Duplex == 2 and dm.Fields & 0x1000
    assert dm.PaperSize == 1 and dm.Fields & 0x0002  # Letter, so a driver left on A4 can't stop two-sided printing
    assert calls == ["doc", "page", "page", "end", "del"]
    assert drawn[0] == (-50, -60, -50 + 5100, -60 + 6600)  # 8.5 x 11 in at 600 dpi, shifted by the unprintable edge


@pytest.mark.parametrize("kw", [{"quirk": "dialog_only"}, {"quirk": "savefile_only"}, {"formats": [devices._BMP]},
                                {"name": "Document Feeder", "category": ""}, {"flatbed_first": False}])
def test_driver_quirks_still_scan(fake_windows, kw):
    """Drivers that only hand scans over through Windows' own route, only save to a file, offer only BMP,
    name the feeder without a category, or have no glass item."""
    fake_windows["d"] = Device(2, **kw)
    from pypdf import PdfReader
    assert len(PdfReader(io.BytesIO(devices.scan_feeder(1, 1, False))).pages) == 2


def test_a_scan_windows_cant_pass_on_gets_a_plain_message(fake_windows):
    fake_windows["d"] = Device(2, quirk="nothing")
    with pytest.raises(devices.DeviceError, match="didn't pass the scan"):
        devices.scan_feeder(1, 1, False)


def test_scanner_list_survives_a_broken_entry_and_labels_connections(fake_windows, monkeypatch):
    import win32com.client as client

    def info(dev_id, props, kind=1):
        def get(name):
            if name not in props:
                raise ComError("no such property")
            return types.SimpleNamespace(Value=props[name])
        return types.SimpleNamespace(DeviceID=dev_id, Type=kind, Properties=get)

    class Broken:
        DeviceID, Type = "broken", 1

        def Properties(self, name):
            raise ComError("The device is offline")
    infos = [info("wsd-1", {"Name": "DCP-L2550DW series", "Port": "WSD-12ab"}), Broken(),
             info("printer", {"Name": "Printer part"}, kind=2),
             info("usb-1", {"Name": "Brother Scanner c1", "Port": "\\\\.\\Usbscan0"})]
    manager = types.SimpleNamespace(DeviceInfos=types.SimpleNamespace(Count=len(infos), Item=lambda i: infos[i - 1]))
    monkeypatch.setattr(client, "Dispatch", lambda name: manager)
    got = [(d["id"], d["name"]) for d in devices.scanners()]
    assert got == [("usb-1", "Brother Scanner c1 (USB)"), ("broken", "Scanner"), ("wsd-1", "DCP-L2550DW series (Wi-Fi)")]


def test_windows_own_usb_scanner_is_listed_and_named_plainly(fake_windows, monkeypatch):
    """Windows 11's built-in eSCL USB driver reports type 65535, not 1: it must still be listed, and Kumark
    must say what's wrong instead of feeding the stack and waiting forever."""
    import win32com.client as client
    port = "SWD\\EsclUsb\\{ab4c318d}"
    props = {"Name": "Brother DCP-L2550DW series", "Port": port, "PnP ID String": "\\\\?\\swd#esclusb#{ab4c318d}"}
    info = types.SimpleNamespace(DeviceID=port, Type=65535, Properties=lambda n: types.SimpleNamespace(Value=props[n]),
                                 Connect=lambda: fake_windows["d"])
    manager = types.SimpleNamespace(DeviceInfos=types.SimpleNamespace(Count=1, Item=lambda i: info))
    monkeypatch.setattr(client, "Dispatch", lambda name: manager)
    assert devices.scanners() == [{"id": port, "name": "Brother DCP-L2550DW series (USB)"}]
    config.update_settings({"scanner_device": port})
    asked = []
    monkeypatch.setattr(devices, "_powershell", lambda args, timeout: asked.append(args) or {"found": False})
    with pytest.raises(devices.DeviceError, match="swapped this printer's scanner driver"):
        devices.scan_feeder(1, 1, False)
    assert "\\\\?\\swd#esclusb#{ab4c318d}" in asked[0]  # Windows Scan was tried first, by the device's own path
    assert fake_windows["d"].item.transfers == 0  # and no paper was fed through WIA


def test_scans_the_windows_scan_way_first(fake_windows, monkeypatch, tmp_path):
    paths = []
    for i in range(3):
        f = tmp_path / f"Scan ({i}).png"
        f.write_bytes(_png())
        paths.append(str(f))
    seen = {}
    monkeypatch.setattr(devices, "_powershell", lambda args, timeout: seen.setdefault("a", args) and {"found": True, "files": paths})
    from pypdf import PdfReader
    assert len(PdfReader(io.BytesIO(devices.scan_feeder(1, 0, True))).pages) == 3
    a = seen["a"]
    assert a[a.index("-Action") + 1] == "scan" and a[a.index("-Duplex") + 1] == "1"
    assert fake_windows["d"].item.transfers == 0  # WIA not needed


@pytest.mark.parametrize("answer, message", [({"found": True, "files": []}, "empty"),
                                             ({"found": True, "error": "x", "hresult": 0x80210003}, "empty"),
                                             ({"found": True, "error": "no feeder", "nofeeder": True}, "no document feeder")])
def test_windows_scan_way_says_what_happened(fake_windows, monkeypatch, answer, message):
    monkeypatch.setattr(devices, "_powershell", lambda args, timeout: answer)
    with pytest.raises(devices.DeviceError, match=message):
        devices.scan_feeder(1, 1, False)


def test_windows_scan_error_falls_back_to_wia(fake_windows, monkeypatch):
    monkeypatch.setattr(devices, "_powershell", lambda args, timeout: {"found": True, "error": "busy", "hresult": 5})
    from pypdf import PdfReader
    assert len(PdfReader(io.BytesIO(devices.scan_feeder(1, 1, False))).pages) == 3


def test_a_driver_that_never_answers_does_not_freeze_kumark(fake_windows, monkeypatch):
    import threading
    release = threading.Event()
    item = fake_windows["d"].item
    monkeypatch.setattr(item, "Transfer", lambda fmt: release.wait(5) and None)
    monkeypatch.setattr(devices, "_STALL", 0.3)
    import time as _t
    t = _t.time()
    with pytest.raises(devices.DeviceError, match="never passed the scan"):
        devices.scan_feeder(1, 1, False)
    assert _t.time() - t < 3
    release.set()


def test_paper_code_from_the_page_size(tmp_path):
    from reportlab.pdfgen import canvas
    out = {}
    for name, size in {"letter": (612, 792), "a4": (595.3, 841.9), "legal": (612, 1008), "b5": (515.9, 728.5), "wide": (792, 612),
                       "a5": (419.5, 595.3), "odd": (300, 500)}.items():
        p = tmp_path / f"{name}.pdf"
        c = canvas.Canvas(str(p), pagesize=size); c.showPage(); c.save()
        out[name] = devices._paper_code(p)
    assert out == {"letter": 1, "a4": 9, "legal": 5, "b5": 13, "wide": 1, "a5": 11, "odd": None}


def test_pages_scanned_before_a_paper_empty_error_are_kept(fake_windows, monkeypatch):
    """Many drivers end a feeder run with "paper empty" after the last page: the pages saved so far are the scan."""
    def fake(args, timeout):
        folder = args[args.index("-Folder") + 1]
        for i in (1, 2, 10):
            with open(f"{folder}/Scan ({i}).png", "wb") as fh:
                fh.write(_png())
        return {"found": True, "error": "The feeder is out of paper", "hresult": 0x80210003}
    monkeypatch.setattr(devices, "_powershell", fake)
    from pypdf import PdfReader
    assert len(PdfReader(io.BytesIO(devices.scan_feeder(1, 0, True))).pages) == 3
    assert fake_windows["d"].item.transfers == 0
    assert devices._natural("Scan (2).png") < devices._natural("Scan (10).png")


def test_a_page_file_without_its_end_is_still_read():
    """Drivers sometimes leave the last page without its end marker, or an empty file: read what is there."""
    from pypdf import PdfReader
    full = _png()
    cut = full[:-40]  # the end of the picture data missing: PIL calls this "image file is truncated"
    pdf = devices.images_to_pdf([full, cut, b""])
    assert len(PdfReader(io.BytesIO(pdf)).pages) == 2
    with pytest.raises(devices.DeviceError, match="couldn't read"):
        devices.images_to_pdf([b"", b"not an image"])


def _mark_pdf(tmp_path):
    from reportlab.pdfgen import canvas
    from station.corrections import RED
    p = tmp_path / "marks.pdf"
    c = canvas.Canvas(str(p), pagesize=(419.5, 595.3))
    c.setStrokeColorRGB(*RED)
    c.setLineWidth(6)
    c.line(100, 300, 300, 300)
    c.showPage()
    c.save()
    return p


def test_marks_print_red_on_a_colour_printer(tmp_path):
    import pypdfium2 as pdfium
    img = devices._page_image(pdfium.PdfDocument(str(_mark_pdf(tmp_path)))[0], True)
    r, g, b = img.getpixel((round(200 * 300 / 72), round((595.3 - 300) * 300 / 72)))
    assert r > 180 and g < 110 and b < 90  # red
    assert img.getpixel((10, 10)) == (255, 255, 255)


def test_marks_print_solid_black_on_a_black_and_white_printer(tmp_path):
    import pypdfium2 as pdfium
    img = devices._page_image(pdfium.PdfDocument(str(_mark_pdf(tmp_path)))[0], False)
    assert img.getpixel((round(200 * 300 / 72), round((595.3 - 300) * 300 / 72))) == (0, 0, 0)
    assert img.getpixel((10, 10)) == (255, 255, 255)


def test_an_unknown_printer_counts_as_black_and_white():
    assert devices._colour_printer("No such printer", "") is False
