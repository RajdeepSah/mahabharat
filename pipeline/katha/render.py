"""script.yaml + shots.yaml + a voice -> one finished vertical video."""

from __future__ import annotations

import hashlib
import json
import multiprocessing
import subprocess
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np

from . import captions, depth, mix, overlay, placeholder, validate, voice
from .media import ffmpeg, seconds
from .models import Basis, Script, Shot, ShotList, load_script, load_shots
from .motion import Air, Clip, Fracture, H, Still, W
from .paths import FONTS, LIBRARY, episode_dir
from .timeline import FPS, PlacedShot, Timeline, build

ENGINE = "8"  # raise this when the look of a shot changes, so cached shots are made again


@dataclass(frozen=True)
class Job:
    shot: Shot
    frames: int
    picture: str
    near: str  # depth file, empty for video
    seed: int
    before: Job | None = None  # the shot we cut from, when the entry blends out of it

    def key(self) -> str:
        def stamp(path: str) -> list:
            return [path, Path(path).stat().st_mtime_ns, Path(path).stat().st_size] if path else []

        parts = [ENGINE, self.shot.model_dump(mode="json"), self.frames, stamp(self.picture), self.seed]
        if self.before:
            parts.append(self.before.key())
        return hashlib.sha256(json.dumps(parts, sort_keys=True).encode()).hexdigest()[:16]


class Scene:
    """One shot, able to draw any of its frames."""

    def __init__(self, job: Job):
        self.job, shot = job, job.shot
        moving = shot.kind == "video" and not job.near
        self.source = Clip(Path(job.picture), job.frames) if moving else (
            Still(Path(job.picture), Path(job.near), shot, job.frames, job.seed))  # fmt: skip
        self.air = Air(shot.particles, shot.flicker, job.seed)
        self.words = None
        if shot.text:
            colour = overlay.TEAL if shot.basis is Basis.FICTION else overlay.GOLD
            layer = overlay.lettering(shot.text, (W, H), 104, colour, 0.40, "next episode")
            self.words = np.asarray(layer).astype(np.float32)

    def frame(self, i: int) -> np.ndarray:
        rgb = self.air.over(self.source.frame(i), i)
        if self.words is not None:
            seen = self.words[:, :, 3:] / 255 * min(1.0, max(0.0, (i - 6) / 14))
            rgb = (rgb * (1 - seen) + self.words[:, :, :3] * seen).astype(np.uint8)
        return rgb


def draw_shot(job: Job, out: str) -> str:
    """Runs in its own process: draw every frame and stream it to a small, nearly lossless file."""
    cv2.setNumThreads(2)
    scene = Scene(job)
    enter = job.shot.enter
    old = Scene(job.before).frame(job.before.frames - 1) if job.before else None
    shatter = Fracture(job.shot.focus) if enter == "fracture" else None
    half = Path(out).with_suffix(".part.mkv")
    encoder = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
         "-i", "pipe:0", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "ultrafast",
         "-crf", "10", "-pix_fmt", "yuv420p", "-threads", "2", str(half)],
        stdin=subprocess.PIPE,
    )  # fmt: skip
    for i in range(job.frames):
        rgb = scene.frame(i)
        if enter == "flash" and i < 7:
            rgb = cv2.addWeighted(rgb, 1, np.full_like(rgb, 255), 0.75 * (1 - i / 7) ** 2, 0)
        elif enter == "fade" and old is not None and i < 12:
            rgb = cv2.addWeighted(rgb, (i + 1) / 13, old, 1 - (i + 1) / 13, 0)
        elif shatter and old is not None and i < shatter.seconds * FPS:
            rgb = shatter.blend(old, rgb, i / (shatter.seconds * FPS))
        encoder.stdin.write(rgb.tobytes())
    encoder.stdin.close()
    if encoder.wait():
        raise RuntimeError(f"ffmpeg could not write shot {job.shot.id}")
    half.rename(out)
    return out


def picture_for(folder: Path, shot: Shot, allow_placeholder: bool) -> tuple[Path, bool]:
    """The shot's file. A missing AI clip falls back to its own keyframe; a missing keyframe to a placeholder."""
    asset = folder / "assets" / shot.asset if shot.asset else None
    if asset and asset.exists():
        return asset, asset.suffix.lower() in (".mp4", ".mov", ".webm", ".mkv")
    still = asset.with_suffix(".png") if asset else None
    if still and still.exists():
        return still, False
    if not allow_placeholder:
        raise FileNotFoundError(f"shot {shot.id} has no picture yet ({shot.asset}). Use --placeholders to render anyway.")
    drawn = folder / "assets" / "placeholder" / f"{shot.id}.png"
    return (drawn if drawn.exists() else placeholder.draw(shot, drawn)), False


def plan_jobs(folder: Path, placed: list[PlacedShot], allow_placeholder: bool) -> list[Job]:
    jobs: list[Job] = []
    for n, item in enumerate(placed):
        picture, moving = picture_for(folder, item.shot, allow_placeholder)
        near = "" if moving else str(depth.for_image(picture))
        blend = jobs[-1] if jobs and item.shot.enter in ("fade", "fracture") else None
        if blend and blend.before:
            blend = Job(blend.shot, blend.frames, blend.picture, blend.near, blend.seed)
        jobs.append(Job(item.shot, item.frames, str(picture), near, n + 1, blend))
    return jobs


def assemble(timeline: Timeline, clips: list[str], sound: Path, folder: Path, out: Path, quality: str) -> None:
    """Join the shots, stamp the epic or fiction tag, burn the captions, add the sound."""
    work = folder / "renders" / ".cache"
    listing = work / "shots.txt"
    listing.write_text("".join(f"file '{Path(c).name}'\n" for c in clips), encoding="utf-8")
    subtitles = captions.write(timeline, work / "captions.ass")
    x, y = overlay.TAG_AT
    inputs, graph, last = [], [], "0:v"
    for n, fiction in enumerate((False, True)):
        spans = timeline.spans(fiction)
        badge = work / f"tag-{'fiction' if fiction else 'epic'}.png"
        overlay.tag(fiction).save(badge)
        inputs += ["-i", str(badge)]
        shown = "+".join(f"between(t,{a:.4f},{b - 0.5 / FPS:.4f})" for a, b in spans) or "0"
        graph.append(f"[{last}][{n + 2}:v]overlay={x}:{y}:enable='{shown}'[v{n}]")
        last = f"v{n}"
    fonts = str(FONTS / "mukta").replace("'", r"\'").replace(":", r"\:")
    graph.append(f"[{last}]ass='{subtitles}':fontsdir='{fonts}'[out]")
    preset, crf = {"draft": ("veryfast", "23"), "final": ("medium", "17")}[quality]
    colour = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
    ffmpeg("-v", "error", "-f", "concat", "-safe", "0", "-i", listing, "-i", sound, *inputs,
           "-filter_complex", ";".join(graph), "-map", "[out]", "-map", "1:a", "-r", str(FPS),
           "-c:v", "libx264", "-preset", preset, "-crf", crf, "-pix_fmt", "yuv420p", *colour,
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{timeline.seconds:.4f}", out)  # fmt: skip


def label_guard(script: Script, shots: ShotList, timeline: Timeline) -> None:
    """Last line of defence: every instant of a fiction shot must sit inside a fiction-tag span."""
    spans = timeline.spans(fiction=True)
    for placed in timeline.shots:
        if placed.shot.basis is Basis.FICTION and not any(a <= placed.start and placed.end <= b for a, b in spans):
            raise RuntimeError(f"shot {placed.shot.id} is fiction but would play without its tag")
    if any(line.basis is Basis.FICTION for line in script.lines) and not spans:
        raise RuntimeError("the script has fiction in it but nothing on screen would say so")


def render(name: str, voice_name: str = "standin", lang: str = "en", placeholders: bool = False,
           quality: str = "final", workers: int = 4, say=print) -> tuple[Path, Timeline]:  # fmt: skip
    began, folder = time.time(), episode_dir(name)
    script, shots = load_script(folder), load_shots(folder)
    problems = validate.check_all(script, shots)
    if problems:
        raise ValueError("Fix these before rendering:\n- " + "\n- ".join(problems))
    work = folder / "renders" / ".cache"
    work.mkdir(parents=True, exist_ok=True)

    def step(text: str) -> None:
        say(f"[{time.time() - began:6.1f}s] {text}")

    timeline = build(script, shots, voice.speak_all(folder, script, lang, voice_name))
    label_guard(script, shots, timeline)
    step(f"voice ready: {timeline.seconds:.1f}s, {len(timeline.shots)} shots")
    voice.release()
    jobs = plan_jobs(folder, timeline.shots, placeholders)
    depth.release()
    step("pictures and depth ready")

    clips = [str(work / f"{job.shot.id}-{job.key()}.mkv") for job in jobs]
    todo = [(job, clip) for job, clip in zip(jobs, clips, strict=True) if not Path(clip).exists()]
    if todo:
        # Fresh processes, not copies of this one: a copy inherits the AI libraries' locks and hangs.
        fresh = multiprocessing.get_context("spawn")
        with ProcessPoolExecutor(max_workers=min(workers, len(todo)), mp_context=fresh) as pool:
            list(pool.map(draw_shot, *zip(*todo, strict=True)))
    step(f"{len(todo)} shots drawn, {len(jobs) - len(todo)} reused")

    music = LIBRARY / "music" / shots.music if shots.music else None
    sound = mix.mix(timeline, music, work / "mix.wav")
    step("sound mixed")
    tail = "-placeholder" if any("placeholder" in job.picture for job in jobs) else ""
    out = folder / "renders" / f"{name}-{lang}-{voice_name}{tail}{'-draft' if quality == 'draft' else ''}.mp4"
    assemble(timeline, clips, sound, folder, out, quality)
    step(f"wrote {out.relative_to(folder.parent.parent)} ({seconds(out):.1f}s)")
    return out, timeline
