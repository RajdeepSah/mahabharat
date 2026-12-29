"""Thin wrappers around ffmpeg and ffprobe. Every external call goes through run()."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf

RATE = 48_000


def run(args: list[str], stdin: bytes | None = None) -> tuple[bytes, str]:
    done = subprocess.run([str(a) for a in args], input=stdin, capture_output=True, check=False)
    log = done.stderr.decode(errors="replace")
    if done.returncode:
        raise RuntimeError(f"{args[0]} failed ({done.returncode}):\n" + "\n".join(log.strip().splitlines()[-8:]))
    return done.stdout, log


def ffmpeg(*args: str | Path, stdin: bytes | None = None) -> tuple[bytes, str]:
    return run(["ffmpeg", "-hide_banner", "-nostats", "-y", *args], stdin)


def probe(path: Path) -> dict:
    out, _ = run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path])
    return json.loads(out)


def seconds(path: Path) -> float:
    return float(probe(path)["format"]["duration"])


def decode(path: Path, rate: int = RATE, channels: int = 1) -> np.ndarray:
    """Any audio file as float32 samples shaped (n, channels)."""
    out, _ = ffmpeg("-v", "error", "-i", path, "-f", "f32le", "-ac", str(channels), "-ar", str(rate), "pipe:1")
    return np.frombuffer(out, dtype=np.float32).reshape(-1, channels).copy()


def write_wav(path: Path, audio: np.ndarray, rate: int = RATE) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(path, audio, rate, subtype="PCM_24")
    return path


def loudness(path: Path, target: float = -14.0, peak: float = -1.5) -> dict[str, float]:
    """EBU R128 numbers for a file, in the form loudnorm wants back for its second pass."""
    _, log = ffmpeg("-i", path, "-af", f"loudnorm=I={target}:TP={peak}:LRA=11:print_format=json", "-f", "null", "-")
    values = json.loads(log[log.rindex("{") : log.rindex("}") + 1])
    return {k: float(v) for k, v in values.items() if k != "normalization_type"}


def normalise(src: Path, dst: Path, target: float = -14.0, peak: float = -1.5) -> Path:
    """Two-pass loudness: measure first, then apply one gain so quiet moments stay quiet."""
    m = loudness(src, target, peak)
    ffmpeg(
        "-v", "error", "-i", src, "-ar", str(RATE), "-c:a", "pcm_s24le", "-af",
        f"loudnorm=I={target}:TP={peak}:LRA=11:linear=true"
        f":measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
        f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}",
        dst,
    )  # fmt: skip
    return dst
