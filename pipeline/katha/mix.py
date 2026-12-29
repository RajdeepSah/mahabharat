"""Voice, music and effects into one track at broadcast-style loudness."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from . import synth
from .media import RATE, decode, normalise, write_wav
from .paths import LIBRARY
from .timeline import Timeline


def place(track: np.ndarray, clip: np.ndarray, at: float, gain: float = 1.0) -> None:
    """Add a clip to the track in place, cutting whatever falls outside it."""
    a = max(0, round(at * RATE))
    clip = clip if clip.ndim == 2 else clip[:, None]
    part = clip[: max(0, len(track) - a)]
    track[a : a + len(part)] += part * gain


def duck(voice: np.ndarray, depth_db: float = -10.0, attack: float = 0.08, release: float = 0.55) -> np.ndarray:
    """A gain curve for the music: down quickly when someone speaks, back up slowly."""
    hop = RATE // 100
    frames = voice[: len(voice) // hop * hop, 0].reshape(-1, hop)
    speaking = np.sqrt((frames**2).mean(axis=1)) > 0.012
    low, gain, level = 10 ** (depth_db / 20), np.empty(len(speaking)), 1.0
    for i, active in enumerate(speaking):
        target, tau = (low, attack) if active else (1.0, release)
        level += (target - level) * (1 - np.exp(-0.01 / tau))
        gain[i] = level
    return np.interp(np.arange(len(voice)) / hop, np.arange(len(gain)), gain).astype(np.float32)[:, None]


def fit_music(path: Path | None, seconds: float) -> np.ndarray:
    """The episode's music looped to length, or the free drone when there is none."""
    n = int(seconds * RATE)
    if path is None:
        music = synth.drone(seconds)
    else:
        music = decode(path, channels=2)
        fade = RATE * 2
        while len(music) < n:  # overlap each repeat by two seconds so the join is not heard
            ramp = np.linspace(0, 1, fade, dtype=np.float32)[:, None]
            again = decode(path, channels=2)
            music = np.concatenate([music[:-fade], music[-fade:] * (1 - ramp) + again[:fade] * ramp, again[fade:]])
    music = music[:n]
    if len(music) < n:
        music = np.pad(music, ((0, n - len(music)), (0, 0)))
    edge_in, edge_out = int(0.4 * RATE), int(1.6 * RATE)
    music[:edge_in] *= np.linspace(0, 1, edge_in, dtype=np.float32)[:, None]
    music[-edge_out:] *= np.linspace(1, 0, edge_out, dtype=np.float32)[:, None]
    return music


def effect(name: str) -> np.ndarray:
    """A file from the sound library if there is one, otherwise the synthesised version."""
    for ext in ("wav", "mp3", "m4a"):
        path = LIBRARY / "sfx" / f"{name}.{ext}"
        if path.exists():
            return decode(path, channels=1)
    if name not in synth.EFFECTS:
        raise KeyError(f"No sound called '{name}' in assets/library/sfx or in the built-in set")
    return synth.EFFECTS[name]()


def mix(timeline: Timeline, music: Path | None, out: Path, music_gain: float = 0.55, sfx_gain: float = 0.5) -> Path:
    n = round(timeline.seconds * RATE)
    voice = np.zeros((n, 1), dtype=np.float32)
    for line in timeline.lines:
        place(voice, decode(line.spoken.wav), line.start)
    voice *= 0.5 / max(1e-6, float(np.abs(voice).max()))

    track = np.repeat(voice, 2, axis=1)
    bed = fit_music(music, timeline.seconds)[:n]
    track[: len(bed)] += bed * music_gain * duck(voice)[: len(bed)]
    for placed in timeline.shots:
        for name in placed.shot.sfx:
            sound = effect(name)
            place(track, np.repeat(sound, 2, axis=1) if sound.ndim == 2 else np.stack([sound, sound], 1), placed.start, sfx_gain)

    raw = write_wav(out.with_suffix(".raw.wav"), np.clip(track, -1, 1))
    normalise(raw, out)
    raw.unlink()
    return out
