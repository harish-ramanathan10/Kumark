"""Turn an uploaded worksheet PDF into page images."""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

MAX_PAGES = 40


class PdfError(RuntimeError):
    pass


def rasterize(pdf_path: Path, out_dir: Path, dpi: int = 150, max_pages: int = MAX_PAGES, prefix: str = "page") -> list[tuple[Path, int, int, float, float]]:
    """Render every page to PNG.

    Returns [(path, width_px, height_px, width_pt, height_pt), ...]. The point
    sizes are the page as displayed (rotation applied), so the corrections PDF
    can be made exactly the same size as the worksheet it is printed on.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    try:
        import pypdfium2 as pdfium
    except ImportError:
        pdfium = None
    if pdfium is not None:
        try:
            pdf = pdfium.PdfDocument(str(pdf_path))
        except Exception as e:  # damaged, encrypted, not a PDF
            raise PdfError(f"Could not open the PDF ({e}). Is it a valid, unlocked PDF?") from e
        n = len(pdf)
        if n == 0:
            raise PdfError("The PDF has no pages.")
        if n > max_pages:
            raise PdfError(f"The PDF has {n} pages. Upload at most {max_pages} pages at a time.")
        out = []
        for i in range(n):
            page = pdf[i]
            img = page.render(scale=dpi / 72).to_pil().convert("L")
            p = out_dir / f"{prefix}_{i + 1:03d}.png"
            img.save(p)
            wpt, hpt = (float(v) for v in page.get_size())
            if (wpt > hpt) != (img.width > img.height) and abs(wpt - hpt) > 1:
                wpt, hpt = hpt, wpt  # page is rotated
            out.append((p, img.width, img.height, round(wpt, 3), round(hpt, 3)))
            page.close()
        pdf.close()
        return out
    if shutil.which("pdftoppm"):
        tmp = out_dir / f"_{prefix}"
        subprocess.run(["pdftoppm", "-r", str(dpi), "-gray", "-png", str(pdf_path), str(tmp)], check=True, capture_output=True)
        from PIL import Image
        files = sorted(out_dir.glob(f"_{prefix}*.png"))
        if not files:
            raise PdfError("The PDF has no pages.")
        if len(files) > max_pages:
            for f in files:
                f.unlink(missing_ok=True)
            raise PdfError(f"The PDF has {len(files)} pages. Upload at most {max_pages} pages at a time.")
        res = []
        for i, f in enumerate(files, start=1):
            target = out_dir / f"{prefix}_{i:03d}.png"
            f.rename(target)
            with Image.open(target) as im:
                res.append((target, im.width, im.height, im.width * 72 / dpi, im.height * 72 / dpi))
        return res
    raise PdfError("No PDF renderer installed. Run setup.bat again (it installs pypdfium2).")


def sample_truth(pdf_path: Path) -> str:
    """Kumark's own sample worksheets carry their answers in the PDF metadata
    so the demo grader can mark them without an AI key."""
    try:
        from pypdf import PdfReader
        meta = PdfReader(str(pdf_path)).metadata or {}
        subject = str(meta.get("/Subject", "") or "")
        if subject.startswith("kumark-sample:"):
            data = subject[len("kumark-sample:"):]
            json.loads(data)
            return data
    except Exception:
        pass
    return ""


def fingerprint(png_path: Path) -> str:
    """A 256-bit picture hash: two scans of the same page come out nearly equal."""
    from PIL import Image
    with Image.open(png_path) as im:
        small = im.convert("L").resize((16, 16), Image.BILINEAR)
        px = list(small.tobytes())
    avg = sum(px) / len(px)
    bits = "".join("1" if v < avg else "0" for v in px)
    return f"{int(bits, 2):064x}"


def same_picture(a: str, b: str, max_bits: int = 18) -> bool:
    if not a or not b or len(a) != len(b):
        return False
    return bin(int(a, 16) ^ int(b, 16)).count("1") <= max_bits


def page_count(pdf_path: Path) -> int:
    import pypdfium2 as pdfium
    try:
        pdf = pdfium.PdfDocument(str(pdf_path))
    except Exception as e:
        raise PdfError(f"Could not open the PDF ({e}). Is it a valid, unlocked PDF?") from e
    n = len(pdf)
    pdf.close()
    return n
