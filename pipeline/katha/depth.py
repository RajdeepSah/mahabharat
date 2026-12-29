"""How near each part of a picture is, so one still can move like a camera shot."""

from __future__ import annotations

import gc
import hashlib
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np

from .paths import MODELS

MODEL = MODELS / "depth" / "model.onnx"
MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)


@lru_cache(maxsize=1)
def _session():
    import onnxruntime as ort  # loaded only when a new picture needs it

    options = ort.SessionOptions()
    options.intra_op_num_threads = 6
    return ort.InferenceSession(str(MODEL), options, providers=["CPUExecutionProvider"])


def estimate(rgb: np.ndarray) -> np.ndarray:
    """Depth-Anything V2 small. Returns 0 (far) to 1 (near)."""
    h, w = rgb.shape[:2]
    scale = 518 / min(h, w)
    size = (round(w * scale / 14) * 14, round(h * scale / 14) * 14)
    x = cv2.resize(rgb, size, interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    x = ((x - MEAN) / STD).transpose(2, 0, 1)[None]
    session = _session()
    near = session.run(None, {session.get_inputs()[0].name: x})[0].squeeze().astype(np.float32)
    low, high = np.percentile(near, [2, 98])
    near = np.clip((near - low) / max(1e-6, high - low), 0, 1)
    # Grow near things a little, then soften: stretching then lands on the background, not on a face.
    near = cv2.dilate(near, np.ones((7, 7), np.uint8))
    return cv2.GaussianBlur(near, (0, 0), 3.0)


def release() -> None:
    _session.cache_clear()
    gc.collect()


def for_image(path: Path) -> Path:
    """Depth for a picture, worked out once and kept beside it."""
    key = hashlib.sha256(path.read_bytes()).hexdigest()[:16]
    saved = path.parent / ".depth" / f"{path.stem}-{key}.npy"
    if not saved.exists():
        rgb = cv2.cvtColor(cv2.imread(str(path)), cv2.COLOR_BGR2RGB)
        saved.parent.mkdir(exist_ok=True)
        np.save(saved, estimate(rgb).astype(np.float16))
    return saved
