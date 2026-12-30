"""Printer setup: reading the test sheets from real-world scans, and staff checking the pages by eye."""
import io

import numpy as np
import pytest
from PIL import Image, ImageFilter

from station import setup
from test_api import http  # noqa: F401  (fixture)
from test_stacks import signin


def _pages():
    import pypdfium2 as pdfium
    pdf = pdfium.PdfDocument(setup.test_sheets_pdf())
    return [pdf[i].render(scale=100 / 72).to_pil().convert("L") for i in range(len(pdf))]


def _on(im, w, h, x, y, bg=255):
    c = Image.new("L", (w, h), bg)
    c.paste(im, (x, y))
    return c


SCANS = {
    "exact": (lambda im: im, False),
    "legal-length scan area": (lambda im: _on(im, im.width, int(im.height * 14 / 11), 0, 0), False),
    "A4 scan area": (lambda im: _on(im, int(im.width * 8.27 / 8.5), int(im.height * 11.69 / 11), -10, 30), False),
    "margin all round": (lambda im: _on(im, im.width + 60, im.height + 80, 30, 40), False),
    "pulled through crooked": (lambda im: im.rotate(-3, fillcolor=255, expand=True), False),
    "upside down and crooked": (lambda im: im.rotate(178, fillcolor=255, expand=True), True),
    "scaled": (lambda im: im.resize((int(im.width * .96), int(im.height * .96))), False),
    "blurry and grey": (lambda im: Image.fromarray(np.clip(np.asarray(im.filter(ImageFilter.GaussianBlur(1.2)), np.float32) * 0.8 + 35, 0, 255).astype(np.uint8)), False),
    "black scanner border": (lambda im: _on(im, im.width + 40, im.height + 40, 20, 20, bg=0), False),
}


@pytest.mark.parametrize("name", list(SCANS))
def test_test_sheet_codes_are_found_in_real_world_scans(name, tmp_path):
    change, upside = SCANS[name]
    for i, im in enumerate(_pages()):
        p = tmp_path / f"{i}.png"
        change(im).save(p)
        assert setup.read_code(p) == (setup.CODES[i], upside), (name, i)


def _pdf(images):
    from reportlab.lib.utils import ImageReader
    from reportlab.pdfgen import canvas
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=(setup.PW, setup.PH))
    for im in images:
        b = io.BytesIO()
        im.save(b, format="PNG")
        b.seek(0)
        c.drawImage(ImageReader(b), 0, 0, width=setup.PW, height=setup.PH)
        c.showPage()
    c.save()
    return buf.getvalue()


def test_staff_can_confirm_pages_kumark_couldnt_read(http):
    signin(http)
    http("/api/settings", {"scan_type": "flip_reversed"})
    blank = [Image.new("L", im.size, 255) for im in _pages()]  # codes unreadable (say, printed too faint)
    up, down = blank[0::2], blank[1::2][::-1]
    http("/api/setup/scan?pass=1", raw=_pdf(up), ctype="application/pdf")
    http("/api/setup/scan?pass=2", raw=_pdf(down), ctype="application/pdf")
    r = http("/api/setup/check", {})
    assert not r["ok"] and len(r["sheets"]) == 3 and all(sh["up_img"] and sh["down_img"] for sh in r["sheets"])
    img, h = http(f"/api/setup/pages/{r['sheets'][0]['up_img']}")
    assert img[:8] == b"\x89PNG\r\n\x1a\n"
    http("/api/setup/pages/..%2Fscan.json", expect=404)
    r = http("/api/setup/confirm", {})
    assert r["ok"] and r["confirmed"] and [(s["up"], s["down"]) for s in r["sheets"]] == [("1a", "1b"), ("2a", "2b"), ("3a", "3b")]
    assert http("/api/setup/marks", {"attempt": 1})["files"]  # the next step works from the confirmed pages


def test_confirm_needs_three_sheets(http):
    signin(http)
    http("/api/settings", {"scan_type": "flip_reversed"})
    one = [Image.new("L", (850, 1100), 255)] * 2
    http("/api/setup/scan?pass=1", raw=_pdf(one), ctype="application/pdf")
    http("/api/setup/scan?pass=2", raw=_pdf(one), ctype="application/pdf")
    http("/api/setup/check", {})
    assert "not 3" in http("/api/setup/confirm", {}, expect=400)["error"]
