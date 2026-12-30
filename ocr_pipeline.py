"""Fine-tuned small-text EasyOCR inference pipeline for Cyberbullying Detection."""

from __future__ import annotations

import io
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

BASE_DIR = Path(__file__).resolve().parent
OCR_MODEL_DIR = BASE_DIR / "models" / "ocr"
OCR_USER_NET_DIR = OCR_MODEL_DIR / "user_network"

DEFAULT_READ_KWARGS = {
    "mag_ratio": 2.0,
    "canvas_size": 2560,
    "min_size": 8,
    "low_text": 0.3,
    "text_threshold": 0.6,
    "link_threshold": 0.4,
    "width_ths": 0.1,
}

_ocr_reader = None


def _env_flag(name: str, default: bool) -> bool:
    raw = os.environ.get(name)
    if raw is None:
        return default
    return raw.strip().lower() not in ("0", "false", "no", "off", "")


def get_ocr_reader():
    """Lazy-initialize EasyOCR reader (custom ui_small_text by default, stock fallback via USE_CUSTOM_OCR=0)."""
    global _ocr_reader
    if _ocr_reader is None:
        import easyocr

        gpu = _env_flag("OCR_GPU", False)
        use_custom = _env_flag("USE_CUSTOM_OCR", True)
        custom_ready = (
            (OCR_MODEL_DIR / "ui_small_text.pth").exists()
            and (OCR_MODEL_DIR / "craft_mlt_25k.pth").exists()
            and (OCR_USER_NET_DIR / "ui_small_text.py").exists()
            and (OCR_USER_NET_DIR / "ui_small_text.yaml").exists()
        )
        if use_custom and custom_ready:
            _ocr_reader = easyocr.Reader(
                lang_list=["en"],
                gpu=gpu,
                recog_network="ui_small_text",
                model_storage_directory=str(OCR_MODEL_DIR),
                user_network_directory=str(OCR_USER_NET_DIR),
                download_enabled=False,
            )
        else:
            _ocr_reader = easyocr.Reader(
                lang_list=["en"],
                gpu=gpu,
                download_enabled=True,
            )
    return _ocr_reader


def decode_image_bytes(image_bytes: bytes) -> np.ndarray:
    """Decode image bytes via Pillow with EXIF orientation, white alpha compositing, and BGR output."""
    if not image_bytes:
        raise ValueError("The uploaded image file is empty.")
    try:
        with Image.open(io.BytesIO(image_bytes)) as img:
            img = ImageOps.exif_transpose(img)
            has_alpha = img.mode in ("RGBA", "LA") or (
                img.mode == "P" and "transparency" in img.info
            )
            if has_alpha:
                rgba = img.convert("RGBA")
                bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
                rgb = Image.alpha_composite(bg, rgba).convert("RGB")
            else:
                rgb = img.convert("RGB")
            return np.array(rgb, dtype=np.uint8)[:, :, ::-1].copy()
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise ValueError("Could not decode the uploaded image file.") from exc


def box_bounds(bbox: list[list[float]]) -> tuple[int, int, int, int]:
    """Convert 4-point polygon [[x, y], ...] to (x1, y1, x2, y2)."""
    xs = [p[0] for p in bbox]
    ys = [p[1] for p in bbox]
    return int(min(xs)), int(min(ys)), int(max(xs)), int(max(ys))


def _box_overlap_metrics(
    box_a: tuple[int, int, int, int],
    box_b: tuple[int, int, int, int],
) -> tuple[float, float]:
    """Return (IoU, IoA) where IoA is intersection over the smaller box area."""
    ix1 = max(box_a[0], box_b[0])
    iy1 = max(box_a[1], box_b[1])
    ix2 = min(box_a[2], box_b[2])
    iy2 = min(box_a[3], box_b[3])
    inter = max(0, ix2 - ix1) * max(0, iy2 - iy1)
    if inter == 0:
        return 0.0, 0.0
    area_a = max(1, (box_a[2] - box_a[0]) * (box_a[3] - box_a[1]))
    area_b = max(1, (box_b[2] - box_b[0]) * (box_b[3] - box_b[1]))
    iou_val = inter / float(area_a + area_b - inter)
    ioa_val = inter / float(min(area_a, area_b))
    return iou_val, ioa_val


def nms_results(
    items: list[dict],
    iou_threshold: float = 0.4,
    ioa_threshold: float = 0.65,
) -> list[dict]:
    """Deduplicate overlapping tile detections using IoU and intersection-over-smaller-area."""
    ordered = sorted(items, key=lambda x: x["confidence"], reverse=True)
    kept: list[dict] = []
    for item in ordered:
        box = tuple(item["xyxy"])
        duplicate = False
        for existing in kept:
            iou_val, ioa_val = _box_overlap_metrics(box, tuple(existing["xyxy"]))
            if iou_val > iou_threshold or ioa_val > ioa_threshold:
                duplicate = True
                break
        if not duplicate:
            kept.append(item)
    return kept


def _format_result(bbox: list[list[float]], text: str, conf: float) -> dict:
    x1, y1, x2, y2 = box_bounds(bbox)
    return {
        "text": text,
        "confidence": round(float(conf), 4),
        "xyxy": [x1, y1, x2, y2],
        "height_px": y2 - y1,
        "bbox": [[int(p[0]), int(p[1])] for p in bbox],
    }


def run_tiled_inference(
    reader,
    img: np.ndarray,
    tile_size: int = 1280,
    overlap: float = 0.2,
    read_kwargs: dict | None = None,
) -> list[dict]:
    """Run single-pass OCR for normal screenshots or overlapping tiled OCR with NMS for large images."""
    kwargs = read_kwargs or DEFAULT_READ_KWARGS
    h, w = img.shape[:2]
    if tile_size <= 0 or (w <= tile_size and h <= tile_size):
        raw = reader.readtext(img, **kwargs)
        return [_format_result(bbox, text, conf) for bbox, text, conf in raw]

    stride = max(64, int(tile_size * (1.0 - overlap)))
    xs = list(range(0, max(1, w - tile_size + 1), stride))
    ys = list(range(0, max(1, h - tile_size + 1), stride))
    if xs[-1] + tile_size < w:
        xs.append(max(0, w - tile_size))
    if ys[-1] + tile_size < h:
        ys.append(max(0, h - tile_size))

    collected: list[dict] = []
    for y0 in ys:
        for x0 in xs:
            tile = img[y0 : min(h, y0 + tile_size), x0 : min(w, x0 + tile_size)]
            raw = reader.readtext(tile, **kwargs)
            for bbox, text, conf in raw:
                shifted = [[float(p[0] + x0), float(p[1] + y0)] for p in bbox]
                collected.append(_format_result(shifted, text, conf))

    return nms_results(collected)


def group_words_into_lines(items: list[dict], y_tol_ratio: float = 0.35) -> list[dict]:
    """Group word-level detections sharing the same horizontal row and join them left-to-right."""
    if not items:
        return []

    ordered = sorted(items, key=lambda r: ((r["xyxy"][1] + r["xyxy"][3]) / 2.0, r["xyxy"][0]))
    rows: list[list[dict]] = []
    row_centers: list[float] = []
    row_heights: list[float] = []

    for item in ordered:
        _, y1, _, y2 = item["xyxy"]
        cy = (y1 + y2) / 2.0
        h = max(1.0, float(y2 - y1))

        placed = False
        for idx, (rcy, rh) in enumerate(zip(row_centers, row_heights)):
            if abs(cy - rcy) <= y_tol_ratio * max(h, rh):
                rows[idx].append(item)
                n = len(rows[idx])
                row_centers[idx] = (rcy * (n - 1) + cy) / n
                row_heights[idx] = max(rh, h)
                placed = True
                break
        if not placed:
            rows.append([item])
            row_centers.append(cy)
            row_heights.append(h)

    lines: list[dict] = []
    for row in rows:
        row.sort(key=lambda r: r["xyxy"][0])
        x1 = min(r["xyxy"][0] for r in row)
        y1 = min(r["xyxy"][1] for r in row)
        x2 = max(r["xyxy"][2] for r in row)
        y2 = max(r["xyxy"][3] for r in row)
        avg_conf = sum(r["confidence"] for r in row) / len(row)
        text = " ".join(r["text"].strip() for r in row if r["text"].strip())
        if not text:
            continue
        lines.append(
            {
                "text": text,
                "confidence": round(avg_conf, 4),
                "xyxy": [x1, y1, x2, y2],
                "height_px": y2 - y1,
                "bbox": [[x1, y1], [x2, y1], [x2, y2], [x1, y2]],
            }
        )
    lines.sort(key=lambda r: (r["xyxy"][1], r["xyxy"][0]))
    return lines


def extract_text_from_bytes(
    image_bytes: bytes,
    min_conf: float = 0.25,
    y_tol_ratio: float = 0.35,
    tile_overlap: float = 0.2,
) -> list[str]:
    """Decode image bytes, run small-text OCR, filter noise, and return ordered line strings."""
    img = decode_image_bytes(image_bytes)
    tile_size = int(os.environ.get("OCR_TILE_SIZE", "1280"))
    reader = get_ocr_reader()
    detections = run_tiled_inference(
        reader=reader,
        img=img,
        tile_size=tile_size,
        overlap=tile_overlap,
        read_kwargs=DEFAULT_READ_KWARGS,
    )
    filtered = [d for d in detections if d["confidence"] >= min_conf and d["text"].strip()]
    lines = group_words_into_lines(filtered, y_tol_ratio=y_tol_ratio)
    return [line["text"] for line in lines]
