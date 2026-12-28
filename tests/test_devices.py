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
    def __init__(self, pages):
        self.left = pages
        self.Properties = Props({devices._INTENT: 0, devices._XRES: 100, devices._YRES: 100})

    def Transfer(self, fmt):
        assert fmt == devices._PNG
        if not self.left:
            raise ComError(-2147352567, "Exception occurred.", (0, None, None, None, 0, -2145320957), None)
        self.left -= 1
        return types.SimpleNamespace(FileData=types.SimpleNamespace(BinaryData=_png()))


class Device:
    def __init__(self, pages, caps=devices._FEEDER):
        self.Properties = Props({devices._DOC_HANDLING_CAPS: caps, devices._DOC_HANDLING_SELECT: 2, devices._PAGES: 0,
                                 devices._DOC_HANDLING_STATUS: devices._FEED_READY})
        self.item = Item(pages)

    def Items(self, i):
        return self.item


@pytest.fixture()
def fake_windows(kumark, monkeypatch):
    dev = {"d": Device(3)}
    info = types.SimpleNamespace(DeviceID="brother-1", Type=1, Properties=lambda n: types.SimpleNamespace(Value="Brother DCP-L2550DW"),
                                 Connect=lambda: dev["d"])
    manager = types.SimpleNamespace(DeviceInfos=types.SimpleNamespace(Count=1, Item=lambda i: info))
    win32com = types.ModuleType("win32com")
    client = types.ModuleType("win32com.client")
    client.Dispatch = lambda name: manager
    win32com.client = client
    for name, mod in {"win32com": win32com, "win32com.client": client, "pythoncom": types.SimpleNamespace(CoInitialize=lambda: None),
                      "pywintypes": types.SimpleNamespace(com_error=ComError)}.items():
        monkeypatch.setitem(sys.modules, name, mod)
    monkeypatch.setattr(devices, "windows", lambda: True)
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
    assert calls == ["doc", "page", "page", "end", "del"]
    assert drawn[0] == (-50, -60, -50 + 5100, -60 + 6600)  # 8.5 x 11 in at 600 dpi, shifted by the unprintable edge
