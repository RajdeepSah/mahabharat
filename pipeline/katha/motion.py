"""Moving pictures from stills: camera, air and light. Frames are RGB, 1080 by 1920."""

from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np

from .media import ffmpeg
from .models import Shot
from .timeline import FPS

W, H = 1080, 1920
OVERSCAN = 1.14  # how much picture is kept outside the frame, for the camera to move into
DETAIL = 1.30  # working size of a still, relative to the output
CELL = 4  # camera maps are worked out on a coarse grid, then enlarged


def cover(rgb: np.ndarray, width: int, height: int) -> np.ndarray:
    """Scale and centre-crop so the picture fills the box."""
    h, w = rgb.shape[:2]
    scale = max(width / w, height / h)
    size = (max(width, round(w * scale)), max(height, round(h * scale)))
    rgb = cv2.resize(rgb, size, interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_CUBIC)
    x, y = (size[0] - width) // 2, (size[1] - height) // 2
    return rgb[y : y + height, x : x + width]


def load(path: Path) -> np.ndarray:
    image = cv2.imread(str(path))
    if image is None:
        raise FileNotFoundError(f"Cannot read the picture {path}")
    return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)


def _vignette() -> np.ndarray:
    y, x = np.mgrid[-1 : 1 : H * 1j, -1 : 1 : W * 1j].astype(np.float32)
    fade = 1 - 0.34 * np.clip((x**2 * 0.55 + y**2 * 0.75) - 0.32, 0, 1) ** 1.2
    return np.repeat((fade * 255).astype(np.uint8)[:, :, None], 3, axis=2)


class Still:
    """One picture plus its depth. Near things move more than far things."""

    def __init__(self, picture: Path, depth: Path, shot: Shot, frames: int, seed: int = 0):
        self.n, self.shot = frames, shot
        sw, sh = round(W * DETAIL), round(H * DETAIL)
        self.src = self._framed(load(picture), sw, sh)
        self.near = self._framed(np.load(depth).astype(np.float32), sw // CELL, sh // CELL)
        self.per_pixel = DETAIL / OVERSCAN
        gx = (np.arange(W // CELL, dtype=np.float32) + 0.5) * CELL - 0.5
        gy = (np.arange(H // CELL, dtype=np.float32) + 0.5) * CELL - 0.5
        self.gx, self.gy = np.meshgrid(gx, gy)
        self.fx, self.fy = shot.focus[0] * W, shot.focus[1] * H
        self.phase = np.random.default_rng(seed).uniform(0, 6.28, 4)

    def _framed(self, picture: np.ndarray, w: int, h: int) -> np.ndarray:
        """The working picture, cut in closer around the focus point when the shot asks for it."""
        z = self.shot.zoom
        big = cover(picture, round(w * z), round(h * z))
        x = round(np.clip(self.shot.focus[0] * big.shape[1] - w / 2, 0, big.shape[1] - w))
        y = round(np.clip(self.shot.focus[1] * big.shape[0] - h / 2, 0, big.shape[0] - h))
        return big[y : y + h, x : x + w]

    def camera(self, i: int) -> tuple[float, float, float]:
        """Zoom and sideways/vertical travel at frame i, plus a hand-held tremble."""
        p, k, t = i / max(1, self.n - 1), self.shot.strength, i / FPS
        zoom, x, y = 0.035 * p * k, 0.0, 0.0
        match self.shot.motion:
            case "push":
                zoom = 0.12 * p * k
            case "pull":
                zoom = 0.12 * (1 - p) * k
            case "drift_left":
                x = (0.5 - p) * 84 * k
            case "drift_right":
                x = (p - 0.5) * 84 * k
            case "rise":
                y = (0.5 - p) * 110 * k
            case "fall":
                y = (p - 0.5) * 110 * k
        a, b, c, d = self.phase
        x += 2.2 * np.sin(1.1 * t + a) + 1.1 * np.sin(2.7 * t + b)
        y += 2.6 * np.sin(0.9 * t + c) + 1.0 * np.sin(2.3 * t + d)
        return zoom, x, y

    def frame(self, i: int) -> np.ndarray:
        zoom, x, y = self.camera(i)
        k, sh, sw = self.per_pixel, *self.src.shape[:2]

        def source(near: np.ndarray | float) -> tuple[np.ndarray, np.ndarray]:
            s = 1 + zoom * (0.45 + 0.9 * near)
            travel = 0.25 + 0.75 * near
            u = (self.gx - self.fx) / s + self.fx - W / 2 + x * travel
            v = (self.gy - self.fy) / s + self.fy - H / 2 + y * travel
            return (sw / 2 + u * k).astype(np.float32), (sh / 2 + v * k).astype(np.float32)

        flat_x, flat_y = source(0.5)
        near = cv2.remap(self.near, flat_x / CELL, flat_y / CELL, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        mx, my = source(near)
        mx, my = cv2.resize(mx, (W, H)), cv2.resize(my, (W, H))
        return cv2.remap(self.src, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


class Clip:
    """An AI video clip, cut to length. It is slowed by a quarter at most, never looped."""

    def __init__(self, path: Path, frames: int):
        from .media import seconds

        have, need = seconds(path), frames / FPS
        slow = max(1.0, need / max(0.1, have - 0.04))
        if slow > 1.25:
            raise ValueError(f"{path.name} is {have:.1f}s but the shot needs {need:.1f}s")
        smooth = f"setpts={slow:.5f}*PTS,framerate=fps={FPS}" if slow > 1.001 else f"fps={FPS}"
        fit = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}"
        raw, _ = ffmpeg("-v", "error", "-i", path, "-vf", f"{smooth},{fit}", "-frames:v", str(frames),
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1")  # fmt: skip
        self.data = np.frombuffer(raw, dtype=np.uint8).reshape(-1, H, W, 3)

    def frame(self, i: int) -> np.ndarray:
        return self.data[min(i, len(self.data) - 1)].copy()


class Air:
    """What floats between the camera and the scene. It hides that the picture is flat."""

    def __init__(self, kind: str, flicker: float, seed: int):
        rng = np.random.default_rng(seed + 101)
        self.kind, self.flicker, self.vignette = kind, flicker, _vignette()
        self.wobble = rng.uniform(0, 6.28, 3)
        if kind in ("dust", "embers"):
            n = 70 if kind == "dust" else 85
            self.pos = rng.uniform((0, 0), (W, H), (n, 2))
            self.size = rng.integers(2, 7 if kind == "dust" else 6, n)
            self.sway = rng.uniform(0, 6.28, n)
            speed = (rng.uniform(-14, 14, n), rng.uniform(-22, 6, n)) if kind == "dust" else (
                rng.uniform(-26, 34, n), rng.uniform(-190, -60, n))  # fmt: skip
            self.speed = np.stack(speed, axis=1)
            self.glow = rng.uniform(0.18, 0.6, n) if kind == "dust" else rng.uniform(0.45, 1.0, n)
            self.colour = np.array([255, 226, 176] if kind == "dust" else [255, 146, 52], dtype=np.float32)
        elif kind == "mist":
            self.sheet = self._cloud(rng)
        elif kind == "rain":
            self.sheet = self._streaks(rng)

    @staticmethod
    def _cloud(rng: np.random.Generator) -> np.ndarray:
        """Soft noise that wraps at the edges, thickest near the ground."""
        noise = np.fft.rfft2(rng.normal(0, 1, (480, 540)))
        fy, fx = np.fft.fftfreq(480)[:, None], np.fft.rfftfreq(540)[None]
        noise = np.fft.irfft2(noise / (0.00025 + (fx * 2.4) ** 2 + fy**2) ** 1.25, (480, 540))
        noise = np.clip((noise - noise.mean()) / noise.std() * 0.24 + 0.45, 0, 1)
        return cv2.resize((noise * 255).astype(np.uint8), (W * 2, H))

    @staticmethod
    def _streaks(rng: np.random.Generator) -> np.ndarray:
        sheet = np.zeros((H, W), np.uint8)
        for x, y in rng.uniform((0, 0), (W, H), (260, 2)):
            length, light = rng.integers(34, 92), int(rng.integers(38, 110))
            cv2.line(sheet, (int(x), int(y)), (int(x - length * 0.12), int(y + length)), light, 1, cv2.LINE_AA)
        return sheet

    def over(self, rgb: np.ndarray, i: int) -> np.ndarray:
        t = i / FPS
        if self.kind in ("dust", "embers"):
            self._specks(rgb, t)
        elif self.kind == "mist":
            shift = int(t * 26) % (W * 2)
            sheet = np.roll(self.sheet, -shift, axis=1)[:, :W]
            ground = (np.linspace(0, 1, H, dtype=np.float32)[:, None] ** 1.6) * 0.38 + 0.03
            fog = (sheet * ground).astype(np.uint8)
            rgb = cv2.add(rgb, cv2.merge([fog, fog, cv2.convertScaleAbs(fog, alpha=1.06)]))
        elif self.kind == "rain":
            sheet = np.roll(self.sheet, int(t * 2300) % H, axis=0)
            rgb = cv2.add(rgb, cv2.merge([sheet, sheet, sheet]))
        if self.flicker:
            a, b, c = self.wobble
            pulse = np.sin(9.1 * t + a) * 0.5 + np.sin(14.7 * t + b) * 0.3 + np.sin(3.3 * t + c) * 0.4
            rgb = cv2.convertScaleAbs(rgb, alpha=float(1 + 0.075 * self.flicker * pulse))
        return cv2.multiply(rgb, self.vignette, scale=1 / 255)

    def _specks(self, rgb: np.ndarray, t: float) -> None:
        pos = self.pos + self.speed * t
        pos[:, 0] += 16 * np.sin(0.8 * t + self.sway)
        pos %= (W, H)
        light = self.glow * (0.65 + 0.35 * np.sin(2.1 * t + self.sway))
        for (x, y), r, a in zip(pos.astype(int), self.size, light, strict=True):
            box = r * 3
            x0, y0, x1, y1 = max(0, x - box), max(0, y - box), min(W, x + box), min(H, y + box)
            if x1 <= x0 or y1 <= y0:
                continue
            gx = np.arange(x0, x1) - x
            gy = (np.arange(y0, y1) - y)[:, None]
            blob = np.exp(-(gx**2 + gy**2) / (2 * (r * 0.8) ** 2))[:, :, None] * a * self.colour
            rgb[y0:y1, x0:x1] = cv2.add(rgb[y0:y1, x0:x1], blob.astype(np.uint8))


class Fracture:
    """The show's signature: the gold world cracks, and shards of a teal one show through."""

    seconds = 0.95

    def __init__(self, focus: tuple[float, float], seed: int = 5):
        rng = np.random.default_rng(seed)
        cols, rows = 8, 14
        gx, gy = np.meshgrid(np.arange(cols), np.arange(rows))
        seeds = (np.stack([gx, gy], -1).reshape(-1, 2) + rng.uniform(0.08, 0.92, (cols * rows, 2))) * (W / cols, H / rows)
        blank = np.full((H, W), 255, np.uint8)
        for x, y in seeds.astype(int):
            blank[min(y, H - 1), min(x, W - 1)] = 0
        _, labels = cv2.distanceTransformWithLabels(blank, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        far = np.hypot(seeds[:, 0] - focus[0] * W, seeds[:, 1] - focus[1] * H)
        turn = 0.06 + 0.72 * far / far.max() + rng.uniform(0, 0.16, len(far))
        order = np.zeros(labels.max() + 1, np.float32)
        for (x, y), when in zip(seeds.astype(int), turn, strict=True):
            order[labels[min(y, H - 1), min(x, W - 1)]] = when
        self.turn = order[labels]
        edge = (labels != np.roll(labels, 1, 0)) | (labels != np.roll(labels, 1, 1))
        edge = cv2.dilate(edge.astype(np.uint8) * 255, np.ones((3, 3), np.uint8)).astype(np.float32) / 255
        self.edge = np.clip(edge + 0.9 * cv2.GaussianBlur(edge, (0, 0), 7), 0, 1)

    def blend(self, old: np.ndarray, new: np.ndarray, p: float) -> np.ndarray:
        out = np.where((self.turn <= p)[:, :, None], new, old)
        near = np.clip(1 - np.abs(self.turn - p - 0.05) * 5.5, 0, 1) * self.edge
        glow = near[:, :, None] * np.array([150, 255, 240], np.float32)
        return cv2.add(out, glow.astype(np.uint8))
