"""Look at and listen to the finished file. An episode that fails here stays a draft."""

from __future__ import annotations

import re
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from difflib import SequenceMatcher
from pathlib import Path

import numpy as np
from PIL import Image

from . import align, overlay
from .media import ffmpeg, loudness, probe
from .models import Basis
from .timeline import FPS, Timeline, plain

SHORTEST, LONGEST = 60, 88  # seconds. Facebook Reels stop at 90.


@dataclass
class Result:
    name: str
    ok: bool
    detail: str


def grab(video: Path, at: float, crop: str = "") -> np.ndarray:
    size = [int(v) for v in crop.split(":")[:2]] if crop else [1080, 1920]
    vf = ["-vf", f"crop={crop}"] if crop else []
    raw, _ = ffmpeg("-v", "error", "-ss", f"{at:.3f}", "-i", video, "-frames:v", "1", *vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1")
    return np.frombuffer(raw, np.uint8).reshape(size[1], size[0], 3)


def check_format(video: Path) -> Result:
    info = probe(video)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next(s for s in info["streams"] if s["codec_type"] == "audio")
    got = (v["codec_name"], v["width"], v["height"], v["r_frame_rate"], v["pix_fmt"], a["codec_name"], a["sample_rate"])
    want = ("h264", 1080, 1920, f"{FPS}/1", "yuv420p", "aac", "48000")
    return Result("format", got == want, " ".join(map(str, got)))


def check_length(video: Path) -> Result:
    long = float(probe(video)["format"]["duration"])
    return Result("length", SHORTEST <= long <= LONGEST, f"{long:.1f}s (allowed {SHORTEST}-{LONGEST}s)")


def check_loudness(video: Path) -> Result:
    m = loudness(video)
    ok = abs(m["input_i"] + 14) <= 1 and m["input_tp"] <= -1.0
    return Result("loudness", ok, f"{m['input_i']:.1f} LUFS, peak {m['input_tp']:.1f} dBTP (want -14, at most -1)")


def check_black(video: Path) -> Result:
    _, log = ffmpeg("-i", video, "-vf", "blackdetect=d=0.25:pix_th=0.08", "-an", "-f", "null", "-")
    gaps = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", log)
    return Result("no black gaps", not gaps, "none" if not gaps else ", ".join(f"{a}-{b}s" for a, b in gaps))


def check_captions(video: Path, timeline: Timeline) -> Result:
    """Transcribe the final mix, music and all, and compare it with the times the captions use."""
    script = [w for line in timeline.lines for w in line.words]
    heard = align.listen(video, hint=" ".join(w.text for w in script))
    a, b = [plain(w.text) for w in script], [plain(w) for w, _, _ in heard]
    gaps = [
        abs(script[m.a + k].start - heard[m.b + k][1])
        for m in SequenceMatcher(a=a, b=b, autojunk=False).get_matching_blocks()
        for k in range(m.size)
    ]
    share = len(gaps) / len(script)
    middle, worst = (float(np.median(gaps)), float(np.percentile(gaps, 95))) if gaps else (9.9, 9.9)
    ok = share >= 0.7 and middle <= 0.15 and worst <= 0.5
    return Result("captions in sync", ok, f"{share:.0%} of words heard; off by {middle:.2f}s typically, {worst:.2f}s at the 95th percentile")


def tag_error(frame: np.ndarray, fiction: bool) -> float:
    """Average colour difference from the real tag, looking only at its solid parts (0 is identical)."""
    art = np.asarray(overlay.tag(fiction)).astype(np.float32)
    solid = art[:, :, 3] > 250
    return float(np.abs(art[solid][:, :3] - frame[solid].astype(np.float32)).mean())


def check_tags(video: Path, timeline: Timeline) -> Result:
    """Look at the pixels at the start, middle and end of every shot. The right tag must be there."""
    x, y = overlay.TAG_AT
    wrong = []
    for placed in timeline.shots:
        fiction = placed.shot.basis is Basis.FICTION
        w, h = overlay.tag(fiction).size
        for frame in (placed.first + 1, (placed.first + placed.last) // 2, placed.last - 2):
            seen = tag_error(grab(video, frame / FPS, f"{w}:{h}:{x}:{y}"), fiction)
            if seen > 40:
                wrong.append(f"{placed.shot.id} at {frame / FPS:.1f}s")
    total = sum(p.shot.basis is Basis.FICTION for p in timeline.shots)
    detail = f"{len(timeline.shots)} shots, {total} of them fiction, all labelled" if not wrong else "missing on " + ", ".join(wrong)
    return Result("epic or fiction tag", not wrong, detail)


def contact_sheet(video: Path, timeline: Timeline, out: Path, columns: int = 5) -> Path:
    """One frame from the middle of every shot, on one page, for a person to check."""
    w, h = 324, 576
    count = len(timeline.shots)
    sheet = Image.new("RGB", (columns * w, -(-count // columns) * h))
    for n, placed in enumerate(timeline.shots):
        frame = Image.fromarray(grab(video, (placed.start + placed.end) / 2)).resize((w, h), Image.LANCZOS)
        sheet.paste(frame, (n % columns * w, n // columns * h))
    sheet.save(out, quality=88)
    return out


def inspect(video: Path, timeline: Timeline) -> list[Result]:
    """Every check, side by side: none of them depends on another."""
    checks = [
        lambda: check_format(video), lambda: check_length(video), lambda: check_loudness(video), lambda: check_black(video),
        lambda: check_tags(video, timeline), lambda: check_captions(video, timeline),
    ]  # fmt: skip
    with ThreadPoolExecutor(max_workers=3) as pool:
        return [job.result() for job in [pool.submit(c) for c in checks]]
