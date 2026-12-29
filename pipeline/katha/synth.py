"""Music and effects made from arithmetic, so a render never needs a paid sound."""

from __future__ import annotations

import numpy as np

from .media import RATE


def _t(seconds: float) -> np.ndarray:
    return np.arange(int(seconds * RATE), dtype=np.float32) / RATE


def _smooth_noise(n: int, step: int, rng: np.random.Generator) -> np.ndarray:
    """Slowly wandering values in -1..1, one new target every `step` samples."""
    points = rng.uniform(-1, 1, n // step + 3)
    return np.interp(np.arange(n) / step, np.arange(len(points)), points).astype(np.float32)


def _lowpass(x: np.ndarray, hertz: float) -> np.ndarray:
    spectrum = np.fft.rfft(x)
    freq = np.fft.rfftfreq(len(x), 1 / RATE)
    return np.fft.irfft(spectrum / (1 + (freq / hertz) ** 4), len(x)).astype(np.float32)


def pluck(hertz: float, seconds: float, rng: np.random.Generator) -> np.ndarray:
    """One tanpura-like string: many harmonics, the upper ones blooming late and fading slowly."""
    t = _t(seconds)
    out = np.zeros_like(t)
    for h in range(1, 19):
        bloom = 1 - np.exp(-t * (14 / h + 1.5))
        decay = np.exp(-t * (0.42 + 0.05 * h))
        drift = 1 + 0.0006 * rng.uniform(-1, 1)
        out += (1 / h**0.85) * bloom * decay * np.sin(2 * np.pi * hertz * h * drift * t + rng.uniform(0, 6.28))
    return out


def drone(seconds: float, root: float = 69.3, seed: int = 7) -> np.ndarray:
    """A slow Pa-Sa-Sa-Sa cycle in stereo, with a low bowed note under it."""
    rng = np.random.default_rng(seed)
    n = int(seconds * RATE)
    out = np.zeros((n, 2), dtype=np.float32)
    notes = [root * 1.5, root * 2, root * 2, root]
    at, i = 0.0, 0
    while at < seconds:
        note = pluck(notes[i % 4], min(6.0, seconds - at + 0.1), rng)
        a = int(at * RATE)
        chunk = note[: n - a]
        pan = 0.5 + 0.22 * (-1) ** i
        out[a : a + len(chunk), 0] += chunk * (1 - pan)
        out[a : a + len(chunk), 1] += chunk * pan
        at += 1.35 + 0.05 * rng.uniform(-1, 1)
        i += 1
    t = _t(seconds)[:n]
    bed = sum(np.sin(2 * np.pi * root * k * t) / k**1.6 for k in (1, 2, 3)) * (0.6 + 0.25 * _smooth_noise(n, RATE * 3, rng))
    out += 0.5 * bed[:, None].astype(np.float32)
    return 0.25 * out / np.abs(out).max()


def drum(seconds: float = 1.8, hertz: float = 58, seed: int = 1) -> np.ndarray:
    rng = np.random.default_rng(seed)
    t = _t(seconds)
    body = np.sin(2 * np.pi * (hertz * t + 5 * (1 - np.exp(-t * 26)))) * np.exp(-t * 3.4)
    skin = _lowpass(rng.normal(0, 1, len(t)).astype(np.float32), 1400) * np.exp(-t * 46) * 0.7
    return 0.8 * (body + skin) / np.abs(body + skin).max()


def wind(seconds: float, seed: int = 2) -> np.ndarray:
    rng = np.random.default_rng(seed)
    air = _lowpass(rng.normal(0, 1, int(seconds * RATE)).astype(np.float32), 420)
    air *= 0.55 + 0.45 * _smooth_noise(len(air), RATE // 2, rng)
    return 0.3 * air / np.abs(air).max()


def crack(seconds: float = 1.3, seed: int = 3) -> np.ndarray:
    """Stone splitting: a burst of sharp ticks that thin out, over a low thud."""
    rng = np.random.default_rng(seed)
    t = _t(seconds)
    out = np.zeros_like(t)
    for _ in range(70):
        a = int(min(rng.exponential(0.16), seconds - 0.06) * RATE)
        tick = rng.normal(0, 1, 1500) * np.exp(-np.arange(1500) / rng.uniform(40, 320))
        out[a : a + 1500][: len(out) - a] += tick[: len(out) - a].astype(np.float32) * rng.uniform(0.2, 1)
    out += 1.6 * np.sin(2 * np.pi * 46 * t) * np.exp(-t * 5)
    return 0.75 * out / np.abs(out).max()


def shimmer(seconds: float = 2.4, seed: int = 4) -> np.ndarray:
    rng = np.random.default_rng(seed)
    t = _t(seconds)
    out = sum(
        np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-((t - d) ** 2) / 0.5)
        for f, d in zip((1108, 1661, 2217, 3322, 4434), (0.5, 0.7, 0.9, 1.1, 1.3), strict=True)
    )
    return 0.18 * out / np.abs(out).max()


EFFECTS = {"drum": drum, "wind": lambda: wind(4.0), "crack": crack, "shimmer": shimmer}
