"""Free stand-in pictures, so timing, captions and sound can be judged before paying for art."""

from __future__ import annotations

import zlib
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

from .models import Basis, Shot
from .overlay import cinzel, wrap

W, H = 1080, 1920
SKIES = [((38, 22, 30), (226, 132, 58)), ((22, 26, 48), (214, 150, 92)), ((52, 26, 22), (240, 178, 88)),
         ((18, 20, 34), (150, 96, 84))]  # fmt: skip
TEALS = ((8, 26, 38), (70, 190, 180))
CLOTH = {"karna": (190, 88, 34), "krishna": (222, 178, 44), "radha": (72, 92, 140), "duryodhana": (140, 28, 40)}


def draw(shot: Shot, out: Path) -> Path:
    rng = np.random.default_rng(zlib.crc32(shot.id.encode()))
    top, low = TEALS if shot.basis is Basis.FICTION else SKIES[int(rng.integers(len(SKIES)))]
    ramp = np.linspace(0, 1, H, dtype=np.float32)[:, None, None] ** 1.4
    sky = np.array(top, np.float32) * (1 - ramp) + np.array(low, np.float32) * ramp
    sky = np.repeat(sky, W, axis=1)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    sun = np.exp(-(((x - W * rng.uniform(0.25, 0.75)) / 210) ** 2 + ((y - H * 0.42) / 210) ** 2))
    sky += sun[:, :, None] * np.array([120, 90, 40], np.float32)
    grain = cv2.GaussianBlur(rng.normal(0, 1, (H, W, 1)).astype(np.float32), (0, 0), 3)
    image = Image.fromarray(np.clip(sky + grain[:, :, None] * 26, 0, 255).astype(np.uint8))
    pen = ImageDraw.Draw(image)

    for band, shade in ((0.60, 0.42), (0.68, 0.26)):  # far hills, near ground
        edge = [(k * 90, H * band + float(rng.uniform(-46, 46))) for k in range(13)]
        pen.polygon([(0, H), *edge, (W, H)], fill=tuple(int(c * shade) for c in low))
    people = shot.characters or ["someone"]
    tall = 1080 if len(people) == 1 else 860
    for k, name in enumerate(people):
        cx, foot = W * (k + 1) / (len(people) + 1), H * 0.93
        head, body = tall * 0.085, CLOTH.get(name, (60, 48, 44))
        pen.polygon([(cx - tall * 0.13, foot - tall * 0.78), (cx + tall * 0.13, foot - tall * 0.78),
                     (cx + tall * 0.19, foot), (cx - tall * 0.19, foot)], fill=body)  # fmt: skip
        pen.ellipse((cx - head, foot - tall * 0.99, cx + head, foot - tall * 0.79), fill=(58, 34, 24))
    font = cinzel(30, 600)
    for i, line in enumerate(wrap(f"placeholder {shot.id}: {shot.picture}", font, 880)[:4]):
        pen.text((W / 2, 470 + 42 * i), line, font=font, fill=(255, 244, 226), anchor="ma")
    out.parent.mkdir(parents=True, exist_ok=True)
    image.save(out)
    return out
