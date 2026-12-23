"""Image pipeline: identify each scanned page, align it to its blank template,
isolate the handwriting and cut one crop per answer box.

Steps (all on grayscale images at the scan dpi):
  1. align   ORB features + RANSAC homography from the scan to a template
  2. identify score the aligned scan against each expected template: the
             right sheet's printed text lines up, a neighbour's digits do not
  3. extract subtract the (slightly thickened) blank template; what is left
             is the student's pencil
  4. crop    one image per answer region, plus how much ink it holds
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import cv2
import numpy as np

from . import templates

WORK_SCALE = 0.5  # features are found on half-size images for speed
_orb = cv2.ORB_create(nfeatures=4000, scaleFactor=1.2, nlevels=8)
_matcher = cv2.BFMatcher(cv2.NORM_HAMMING)


class PipelineError(RuntimeError):
    pass


@dataclass
class Aligned:
    sheet_id: str
    homography: np.ndarray  # maps scan pixels -> template pixels
    image: np.ndarray  # scan warped into template space
    align_score: float  # 0..1, share of RANSAC inliers
    match_score: float  # 0..1, how well printed content matches


def load_gray(path: str) -> np.ndarray:
    img = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise PipelineError(f"Could not read image {path}")
    return img


def _small(img: np.ndarray) -> np.ndarray:
    return cv2.resize(img, None, fx=WORK_SCALE, fy=WORK_SCALE, interpolation=cv2.INTER_AREA)


def _features(img: np.ndarray):
    kp, des = _orb.detectAndCompute(_small(img), None)
    return kp, des


@lru_cache(maxsize=256)
def _template_features(sid: str):
    blank = templates.load_blank(sid)
    kp, des = _features(blank)
    return blank, kp, des


def clear_cache() -> None:
    _template_features.cache_clear()


def homography(scan: np.ndarray, sid: str, scan_feats=None) -> tuple[np.ndarray, float]:
    blank, kp_t, des_t = _template_features(sid)
    kp_s, des_s = scan_feats or _features(scan)
    if des_s is None or des_t is None or len(kp_s) < 20:
        raise PipelineError("Page has too little detail to align (blank or very faint scan?)")
    pairs = _matcher.knnMatch(des_s, des_t, k=2)
    good = [m for m, n in (p for p in pairs if len(p) == 2) if m.distance < 0.75 * n.distance]
    if len(good) < 25:
        raise PipelineError("Page does not match the expected worksheet layout")
    src = np.float32([kp_s[m.queryIdx].pt for m in good]) / WORK_SCALE
    dst = np.float32([kp_t[m.trainIdx].pt for m in good]) / WORK_SCALE
    h, inliers = cv2.findHomography(src, dst, cv2.RANSAC, 6.0)
    if h is None:
        raise PipelineError("Could not compute alignment")
    return h, float(inliers.sum()) / len(good)


def warp(scan: np.ndarray, h: np.ndarray, sid: str) -> np.ndarray:
    blank = _template_features(sid)[0]
    return cv2.warpPerspective(scan, h, (blank.shape[1], blank.shape[0]), flags=cv2.INTER_LINEAR, borderValue=255)


def _content_mask(sid: str) -> np.ndarray:
    """Printed-content area to compare: everything except answer boxes and the name line."""
    t = templates.load(sid)
    blank = _template_features(sid)[0]
    mask = np.full(blank.shape, 255, np.uint8)
    for r in t["regions"]:
        cv2.rectangle(mask, (r["x"], r["y"]), (r["x"] + r["w"], r["y"] + r["h"]), 0, -1)
    mask[: int(blank.shape[0] * 0.1), : int(blank.shape[1] * 0.6)] = 0  # name/time handwriting
    return mask


def match_score(aligned: np.ndarray, sid: str) -> float:
    """F1 of printed ink: template ink found in the scan, and scan ink explained by the template."""
    blank = _template_features(sid)[0]
    mask = _content_mask(sid) > 0
    t_ink = (blank < 150) & mask
    s_ink = (aligned < 150) & mask
    k = np.ones((7, 7), np.uint8)
    s_near = cv2.dilate(s_ink.astype(np.uint8), k) > 0
    t_near = cv2.dilate(t_ink.astype(np.uint8), k) > 0
    recall = (t_ink & s_near).sum() / max(1, t_ink.sum())
    precision = (s_ink & t_near).sum() / max(1, s_ink.sum())
    return float(2 * recall * precision / max(1e-6, recall + precision))


def identify_and_align(scan: np.ndarray, candidates: list[str]) -> Aligned:
    """Find which expected sheet this scan is, and align it."""
    candidates = [c for c in candidates if templates.exists(c)]
    if not candidates:
        raise PipelineError("No templates exist for the expected sheets. Add them on the Worksheets screen.")
    feats = _features(scan)
    best: Aligned | None = None
    ref_h = None
    ref_err = None
    # Sheets in one level usually share a layout, so align once to the first
    # candidate and score every candidate on that warp; fall back to aligning
    # to each candidate when the shared warp does not fit well.
    try:
        ref_h, ref_inl = homography(scan, candidates[0], feats)
    except PipelineError as e:
        ref_err = e
    for sid in candidates:
        try:
            if ref_h is not None and _template_features(sid)[0].shape == _template_features(candidates[0])[0].shape:
                h, inl = ref_h, ref_inl
                aligned = warp(scan, h, sid)
                score = match_score(aligned, sid)
                if score < 0.6:
                    h, inl = homography(scan, sid, feats)
                    aligned = warp(scan, h, sid)
                    score = match_score(aligned, sid)
            else:
                h, inl = homography(scan, sid, feats)
                aligned = warp(scan, h, sid)
                score = match_score(aligned, sid)
        except PipelineError as e:
            ref_err = ref_err or e
            continue
        if best is None or score > best.match_score:
            best = Aligned(sid, h, aligned, inl, score)
    if best is None:
        raise ref_err or PipelineError("Page could not be matched to any expected sheet")
    return best


def ink_mask(aligned: np.ndarray, sid: str) -> np.ndarray:
    blank = _template_features(sid)[0]
    thick = cv2.erode(blank, np.ones((7, 7), np.uint8))  # darker + wider printed strokes
    diff = cv2.subtract(thick, aligned)  # > 0 where the scan is darker than the template
    _, mask = cv2.threshold(diff, 60, 255, cv2.THRESH_BINARY)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    return mask


def crops(aligned: Aligned, pad_mm: float = 3.0) -> list[dict]:
    t = templates.load(aligned.sheet_id)
    pad = int(round(pad_mm / 25.4 * t.get("dpi", 300)))
    mask = ink_mask(aligned.image, aligned.sheet_id)
    h, w = aligned.image.shape
    out = []
    for r in t["regions"]:
        x0, y0 = max(0, r["x"] - pad), max(0, r["y"] - pad)
        x1, y1 = min(w, r["x"] + r["w"] + pad), min(h, r["y"] + r["h"] + pad)
        crop = aligned.image[y0:y1, x0:x1]
        ink = mask[r["y"]:r["y"] + r["h"], r["x"]:r["x"] + r["w"]]
        out.append({"q": r["q"], "image": crop, "ink_ratio": float((ink > 0).mean()), "box": (x0, y0, x1, y1)})
    return out


def to_template_px(h: np.ndarray, pts: np.ndarray) -> np.ndarray:
    return cv2.perspectiveTransform(pts.reshape(-1, 1, 2).astype(np.float64), h).reshape(-1, 2)


def to_scan_px(h: np.ndarray, pts: np.ndarray) -> np.ndarray:
    return cv2.perspectiveTransform(pts.reshape(-1, 1, 2).astype(np.float64), np.linalg.inv(h)).reshape(-1, 2)
