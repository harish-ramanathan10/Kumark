"""Kumark station web server.

A small JSON API plus the web app, served on http://127.0.0.1:8000 only
(never on the network), using Python's built-in HTTP server so the station
needs no web framework.
"""
from __future__ import annotations

import base64
import json
import mimetypes
import re
import sys
import threading
import time
import traceback
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import cv2
import numpy as np

from . import batches, calibration, config, db, devices, overlay, pipeline, samples, students, templates

ROUTES: list[tuple[str, re.Pattern, callable]] = []


def route(method: str, pattern: str):
    rx = re.compile("^" + re.sub(r"\{(\w+)\}", r"(?P<\1>[^/]+)", pattern) + "$")

    def deco(fn):
        ROUTES.append((method, rx, fn))
        return fn

    return deco


class ApiError(Exception):
    def __init__(self, message: str, status: int = 400):
        super().__init__(message)
        self.status = status


class Raw:
    def __init__(self, body: bytes, content_type: str, filename: str | None = None):
        self.body, self.content_type, self.filename = body, content_type, filename


# ------------------------------------------------------------------ status
@route("GET", "/api/status")
def api_status(req):
    return {"settings": config.public_settings(), "device": devices.status(), "kpis": batches.kpis(),
            "calibration": calibration.summary(), "templates": len(templates.list_all())}


@route("GET", "/api/settings")
def api_settings(req):
    return config.public_settings()


@route("POST", "/api/settings")
def api_settings_save(req):
    body = req.json()
    body.pop("gemini_api_key", None)
    if "gemini_api_key_new" in body:  # saved to .env, never to settings.json
        _save_env_key(body.pop("gemini_api_key_new").strip())
    config.update_settings(body)
    pipeline.clear_cache()
    return config.public_settings()


def _save_env_key(key: str) -> None:
    import os
    env = config.ROOT / ".env"
    lines = env.read_text(encoding="utf-8").splitlines() if env.exists() else []
    lines = [l for l in lines if not l.strip().startswith("GEMINI_API_KEY=")]
    if key:
        lines.append(f"GEMINI_API_KEY={key}")
    env.write_text("\n".join(lines) + "\n", encoding="utf-8")
    os.environ["GEMINI_API_KEY"] = key


@route("POST", "/api/gemini/test")
def api_gemini_test(req):
    from . import grading
    s = config.get_settings()
    if not s.gemini_api_key:
        raise ApiError("No Gemini API key saved yet.")
    img = np.full((220, 440), 255, np.uint8)
    cv2.putText(img, "42", (120, 160), cv2.FONT_HERSHEY_SCRIPT_SIMPLEX, 4, 50, 8, cv2.LINE_AA)
    png = grading.crop_png(img)
    readings = grading._read_gemini([{"q": 1, "png": png}], s)
    r = readings[0]
    return {"ok": True, "read": r.text, "confidence": r.confidence, "model": s.gemini_model}


# ------------------------------------------------------------------ devices
@route("GET", "/api/devices/status")
def api_device_status(req):
    return devices.status()


@route("GET", "/api/devices/printers")
def api_printers(req):
    return {"printers": devices.list_printers()}


@route("GET", "/api/devices/scanners")
def api_scanners(req):
    return {"scanners": devices.list_scanners()}


@route("POST", "/api/devices/test-print")
def api_test_print(req):
    out = config.DIRS["calibration"] / "kumark_calibration.pdf"
    calibration.make_pdf(out)
    return {"result": devices.print_pdf(out, duplex=True)}


@route("GET", "/api/calibration")
def api_cal(req):
    return calibration.summary()


@route("POST", "/api/calibration/print")
def api_cal_print(req):
    out = config.DIRS["calibration"] / "kumark_calibration.pdf"
    calibration.make_pdf(out)
    return {"result": devices.print_pdf(out, duplex=True)}


@route("GET", "/api/calibration/pdf")
def api_cal_pdf(req):
    out = config.DIRS["calibration"] / "kumark_calibration.pdf"
    calibration.make_pdf(out)
    return Raw(out.read_bytes(), "application/pdf", "kumark_calibration.pdf")


@route("POST", "/api/calibration/scan")
def api_cal_scan(req):
    side = req.json().get("side", "a")
    folder = config.DIRS["calibration"] / f"scan_{side}_{int(time.time())}"
    if config.get_settings().device_mode == "simulated":
        folder.mkdir(parents=True, exist_ok=True)
        img = calibration_sim_image(side)
        cv2.imwrite(str(folder / "page_0001.png"), img)
        paths = [folder / "page_0001.png"]
    else:
        paths = devices.scan_feeder(folder)
    img = pipeline.load_gray(str(paths[0]))
    return calibration.measure(img, side)


def calibration_sim_image(side: str) -> np.ndarray:
    dpi = config.get_settings().scan_dpi
    px = dpi / 25.4
    w, h = int(calibration.PAGE_W * px), int(calibration.PAGE_H * px)
    img = np.full((h, w), 250, np.uint8)
    dx, dy = (0.8, -0.6) if side == "a" else (-0.5, 1.1)
    for x, y in calibration.DOTS:
        cv2.circle(img, (int((x + dx) * px), int((y + dy) * px)), int(calibration.DOT_R * px), 0, -1, cv2.LINE_AA)
    sx, sy = calibration.SQUARE_C
    hs = calibration.SQUARE / 2
    cv2.rectangle(img, (int((sx - hs + dx) * px), int((sy - hs + dy) * px)), (int((sx + hs + dx) * px), int((sy + hs + dy) * px)), 0, -1)
    return img


# ------------------------------------------------------------------ students
@route("GET", "/api/students")
def api_students(req):
    return {"students": students.list_all()}


@route("POST", "/api/students")
def api_student_create(req):
    b = req.json()
    try:
        return students.create(b.get("display_name", ""), b.get("level", "A"), int(b.get("next_sheet", 1)), b.get("grade", ""))
    except ValueError as e:
        raise ApiError(str(e))


@route("GET", "/api/students/{sid}")
def api_student(req, sid):
    s = students.get(int(sid))
    if not s:
        raise ApiError("Student not found", 404)
    return s


@route("POST", "/api/students/{sid}")
def api_student_update(req, sid):
    return students.update(int(sid), req.json())


# ------------------------------------------------------------------ batches
@route("GET", "/api/batches")
def api_batches(req):
    return {"batches": batches.recent(int(req.query.get("limit", 20)))}


@route("POST", "/api/batches")
def api_batch_create(req):
    b = req.json()
    return batches.create(int(b["student_id"]), int(b["first_sheet"]), int(b["count"]), int(b.get("sides", 2)), b.get("level"))


@route("GET", "/api/batches/{bid}")
def api_batch(req, bid):
    return batches.get(int(bid))


@route("POST", "/api/batches/{bid}/scan")
def api_batch_scan(req, bid):
    batches.start_scan(int(bid), req.json().get("side", "a"))
    return batches.get(int(bid))


@route("POST", "/api/batches/{bid}/upload")
def api_batch_upload(req, bid):
    b = req.json()
    files = [(f["name"], base64.b64decode(f["data"].split(",")[-1])) for f in b.get("files", [])]
    if not files:
        raise ApiError("No files received")
    batches.import_images(int(bid), b.get("side", "a"), files)
    return batches.get(int(bid))


@route("POST", "/api/batches/{bid}/grade")
def api_batch_grade(req, bid):
    batches.start_grade(int(bid))
    return batches.get(int(bid))


@route("POST", "/api/batches/{bid}/print")
def api_batch_print(req, bid):
    batches.start_print(int(bid))
    return batches.get(int(bid))


@route("POST", "/api/batches/{bid}/cancel")
def api_batch_cancel(req, bid):
    batches.cancel(int(bid))
    return batches.get(int(bid))


@route("GET", "/api/batches/{bid}/pdf")
def api_batch_pdf(req, bid):
    p = config.DIRS["prints"] / f"batch_{int(bid)}_marks.pdf"
    if not p.exists():
        raise ApiError("No marks PDF yet", 404)
    return Raw(p.read_bytes(), "application/pdf", p.name)


@route("GET", "/api/batches/{bid}/preview-order")
def api_batch_order(req, bid):
    b = batches.get(int(bid))
    pages = db.q("SELECT * FROM page WHERE batch_id=? AND sheet_id IS NOT NULL", (int(bid),))
    ordered = overlay.order_for_print(pages, config.get_settings().duplex_print and b["sides"] == 2)
    return {"pages": [None if p is None else {"id": p["id"], "sheet_id": p["sheet_id"], "score": p["score"]} for p in ordered]}


# ------------------------------------------------------------------ pages & review
@route("GET", "/api/pages/{pid}")
def api_page(req, pid):
    return batches.page_detail(int(pid))


@route("GET", "/api/pages/{pid}/preview.png")
def api_page_preview(req, pid):
    p = batches.page_detail(int(pid))
    marks = req.query.get("marks", "1") == "1"
    q = req.query.get("q")
    return Raw(overlay.preview_png(p, p["answers"], marks, int(q) if q else None), "image/png")


@route("GET", "/api/review")
def api_review(req):
    return {"items": batches.review_queue(), "threshold": config.get_settings().review_threshold}


@route("GET", "/api/answers/{aid}/crop.png")
def api_crop(req, aid):
    a = db.one("SELECT crop_path FROM answer WHERE id=?", (int(aid),))
    if not a or not a["crop_path"] or not Path(a["crop_path"]).exists():
        raise ApiError("Crop not found", 404)
    return Raw(Path(a["crop_path"]).read_bytes(), "image/png")


@route("POST", "/api/answers/{aid}/verdict")
def api_verdict(req, aid):
    b = req.json()
    return batches.decide(int(aid), b.get("verdict", ""), b.get("text"))


@route("GET", "/api/kpis")
def api_kpis(req):
    return batches.kpis()


# ------------------------------------------------------------------ templates
@route("GET", "/api/templates")
def api_templates(req):
    return {"templates": templates.list_all()}


@route("GET", "/api/templates/{sid}")
def api_template(req, sid):
    if not templates.exists(sid):
        raise ApiError("Template not found", 404)
    return {"template": templates.load(sid), "key": templates.load_key(sid)}


@route("GET", "/api/templates/{sid}/blank.png")
def api_template_blank(req, sid):
    p = templates.folder(sid) / "blank.png"
    if not p.exists():
        raise ApiError("No blank image", 404)
    img = cv2.imread(str(p), cv2.IMREAD_GRAYSCALE)
    scale = float(req.query.get("scale", "0.4"))
    img = cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    ok, buf = cv2.imencode(".png", img)
    return Raw(buf.tobytes(), "image/png")


@route("POST", "/api/templates/{sid}")
def api_template_save(req, sid):
    b = req.json()
    t = templates.load(sid)
    for k in ("regions", "title", "score_box"):
        if k in b:
            t[k] = b[k]
    pipeline.clear_cache()
    return templates.save(sid, None, t)


@route("POST", "/api/templates/{sid}/key")
def api_template_key(req, sid):
    b = req.json()
    return templates.save_key(sid, b.get("answers", {}), b.get("rules"), b.get("checked_by", ""))


@route("POST", "/api/templates/{sid}/copy-regions")
def api_template_copy(req, sid):
    src = req.json().get("from")
    if not src or not templates.exists(src):
        raise ApiError("Source template not found")
    pipeline.clear_cache()
    return templates.copy_regions(src, sid)


@route("POST", "/api/templates/upload-blank")
def api_template_upload(req):
    b = req.json()
    sid = templates.sheet_id(*templates.parse_sheet_id(b["sheet_id"]))
    data = base64.b64decode(b["data"].split(",")[-1])
    img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise ApiError("Could not read that image")
    existing = templates.load(sid) if templates.exists(sid) else {}
    pipeline.clear_cache()
    return templates.save(sid, img, {"title": b.get("title", existing.get("title", "")), "regions": existing.get("regions", []), "dpi": config.get_settings().scan_dpi})


@route("POST", "/api/templates/scan-blanks")
def api_template_scan(req):
    """Scan a stack of blank sheets in order: level, first number, side."""
    b = req.json()
    level, first, side = b["level"].upper(), int(b["first"]), b.get("side", "a")
    folder = config.DIRS["scans"] / f"blanks_{int(time.time())}"
    if config.get_settings().device_mode == "simulated":
        n = int(b.get("count", 5))
        made = samples.install_samples({level: range(first, first + n)})
        return {"created": made, "note": "Simulated mode: sample sheets were generated instead of scanned."}
    paths = devices.scan_feeder(folder)
    created = []
    for i, p in enumerate(paths):
        sid = templates.sheet_id(level, first + i, side)
        img = pipeline.load_gray(str(p))
        existing = templates.load(sid) if templates.exists(sid) else {}
        templates.save(sid, img, {"title": existing.get("title", ""), "regions": existing.get("regions", []), "dpi": config.get_settings().scan_dpi})
        created.append(sid)
    pipeline.clear_cache()
    return {"created": created}


@route("POST", "/api/keys/import")
def api_keys_import(req):
    return templates.import_keys_csv(req.json().get("csv", ""))


@route("POST", "/api/samples/install")
def api_samples(req):
    b = req.json()
    levels = b.get("levels") or {"B": [81, 100], "C": [121, 140]}
    made = samples.install_samples({k: range(v[0], v[1] + 1) for k, v in levels.items()})
    if not students.list_all():
        for name, level, nxt, grade in [("Maya P.", "C", 131, "Grade 3"), ("Arjun S.", "B", 91, "Grade 2"), ("Liam B.", "C", 121, "Grade 1")]:
            students.create(name, level, nxt, grade)
    return {"created": len(made)}


# ------------------------------------------------------------------ server
class Request:
    def __init__(self, handler: "Handler", query: dict):
        self.h = handler
        self.query = query
        self._body = None

    def json(self) -> dict:
        if self._body is None:
            n = int(self.h.headers.get("Content-Length") or 0)
            raw = self.h.rfile.read(n) if n else b""
            self._body = json.loads(raw.decode("utf-8") or "{}") if raw else {}
        return self._body


class Handler(BaseHTTPRequestHandler):
    server_version = "Kumark/0.5"

    def log_message(self, fmt, *args):  # quieter console
        if "/api/batches/" in (args[0] if args else "") and " 200 " in fmt % args:
            return
        sys.stderr.write("%s - %s\n" % (time.strftime("%H:%M:%S"), fmt % args))

    def do_GET(self):
        self._dispatch("GET")

    def do_POST(self):
        self._dispatch("POST")

    def _dispatch(self, method: str):
        url = urlparse(self.path)
        if method == "GET" and not url.path.startswith("/api/"):
            return self._static(url.path)
        query = {k: v[-1] for k, v in parse_qs(url.query).items()}
        for m, rx, fn in ROUTES:
            if m != method:
                continue
            match = rx.match(url.path)
            if not match:
                continue
            try:
                result = fn(Request(self, query), **match.groupdict())
                if isinstance(result, Raw):
                    return self._send(200, result.body, result.content_type, result.filename)
                return self._json(200, result)
            except ApiError as e:
                return self._json(e.status, {"error": str(e)})
            except (batches.BatchError, devices.DeviceError, pipeline.PipelineError, calibration.CalibrationError, ValueError, KeyError) as e:
                return self._json(400, {"error": str(e)})
            except Exception as e:
                traceback.print_exc()
                return self._json(500, {"error": f"Unexpected error: {e}"})
            finally:
                db.close()
        self._json(404, {"error": "Not found"})

    def _static(self, path: str):
        rel = "index.html" if path in ("", "/") else path.lstrip("/")
        f = (config.WEB / rel).resolve()
        if not str(f).startswith(str(config.WEB.resolve())) or not f.is_file():
            f = config.WEB / "index.html"
        ctype = mimetypes.guess_type(str(f))[0] or "application/octet-stream"
        self._send(200, f.read_bytes(), ctype)

    def _json(self, status: int, data):
        self._send(status, json.dumps(data, default=str).encode("utf-8"), "application/json")

    def _send(self, status: int, body: bytes, ctype: str, filename: str | None = None):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        if filename:
            self.send_header("Content-Disposition", f'inline; filename="{filename}"')
        self.end_headers()
        self.wfile.write(body)


def serve(port: int = 8000, open_browser: bool = True) -> None:
    config.ensure_dirs()
    db.connect()
    # Interrupted batches (laptop closed mid-scan) can be resumed from their last step.
    db.run("UPDATE batch SET status=CASE WHEN EXISTS (SELECT 1 FROM page WHERE page.batch_id=batch.id AND page.side='a') THEN 'scanned_a' ELSE 'setup' END, message='Interrupted while scanning. Scan again.' WHERE status='scanning'")
    db.run("UPDATE batch SET status=CASE WHEN sides=2 THEN 'scanned_b' ELSE 'scanned_a' END, message='Interrupted while grading. Grade again.' WHERE status='grading'")
    db.run("UPDATE batch SET status='ready_to_print', message='Interrupted while printing. Print again.' WHERE status='printing'")
    httpd = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    url = f"http://127.0.0.1:{port}"
    print(f"\n  Kumark station running at {url}\n  Mode: {config.get_settings().device_mode} devices, {config.get_settings().ai_provider} AI\n  Close this window to stop.\n")
    if open_browser:
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    serve(int(sys.argv[1]) if len(sys.argv) > 1 else 8000)
