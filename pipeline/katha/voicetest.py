"""A blind listening test: the same words, loudness and music, in files called only A, B and C."""

from __future__ import annotations

import json
import random
from pathlib import Path

import numpy as np

from . import mix, voice
from .media import RATE, decode, ffmpeg, loudness, normalise, write_wav
from .models import load_script
from .paths import episode_dir
from .timeline import LEAD

HINDI_LINE = "l08"  # the winner has to carry the later Hindi dub, so every voice reads one line of it
SCORES = """# Voice test for {episode}

Listen on headphones, then on your phone. Score 1 to 5 before you look at the answers.

| | {columns} |
|---|{rules}|
| Names sound right (Yudhishthira, Duryodhana) | {blank} |
| Emotion fits the scene | {blank} |
| I would listen for six minutes | {blank} |
| Hindi line sounds natural | {blank} |
| **Total** | {blank} |

If you recorded yourself, compare the copies with `reference.mp3` for likeness.
Reveal the answers with: `katha voicetest {episode} --reveal`
"""


def reading(folder: Path, name: str, hindi: bool = True) -> np.ndarray:
    """One narrator's whole take as a mono track, with the script's own pauses."""
    script = load_script(folder)
    spoken = voice.speak_all(folder, script, "en", name)
    parts = [np.zeros((int(LEAD * RATE), 1), np.float32)]
    for line in script.lines:
        parts += [decode(spoken[line.id].wav), np.zeros((int(line.pause_after * RATE), 1), np.float32)]
    line = script.line(HINDI_LINE)
    if hindi and "hi" in line.text and voice.voices()[name]["engine"] != "kokoro":
        take = voice.speak(folder, line, "hi", name, "", "", None)
        parts += [np.zeros((int(1.2 * RATE), 1), np.float32), decode(take.wav)]
    return np.concatenate(parts)


def level(track: np.ndarray, work: Path, target: float = -17.0) -> np.ndarray:
    """Bring a voice to one loudness on its own, before any music, so a louder voice cannot win by being loud."""
    path = write_wav(work / "level.wav", track)
    gain = target - loudness(path)["input_i"]
    path.unlink()
    return track * 10 ** (gain / 20)


def finish(track: np.ndarray, work: Path, out: Path, music: bool) -> None:
    stereo = np.repeat(track, 2, axis=1)
    if music:
        bed = mix.fit_music(None, len(track) / RATE)[: len(track)]
        stereo[: len(bed)] += bed * 0.4 * mix.duck(track)[: len(bed)]
    raw = write_wav(work / "raw.wav", np.clip(stereo, -1, 1))
    normalise(raw, work / "even.wav")
    ffmpeg("-v", "error", "-i", work / "even.wav", "-map_metadata", "-1", "-fflags", "+bitexact", "-b:a", "192k", out)
    raw.unlink()
    (work / "even.wav").unlink()


def make(episode: str, names: list[str]) -> Path:
    folder = episode_dir(episode)
    room = folder / "voicetest"
    room.mkdir(exist_ok=True)
    shuffled = random.SystemRandom().sample(names, len(names))
    letters = [chr(ord("A") + i) for i in range(len(names))]
    for letter, name in zip(letters, shuffled, strict=True):
        finish(level(reading(folder, name), room), room, room / f"{letter}.mp3", music=True)
    if list((folder / "audio" / "in-me").glob("l01.*")):
        finish(level(reading(folder, "me", hindi=False), room), room, room / "reference.mp3", music=False)
    (room / ".answers.json").write_text(json.dumps(dict(zip(letters, shuffled, strict=True))), encoding="utf-8")
    (room / "score.md").write_text(SCORES.format(
        episode=episode, columns=" | ".join(letters), rules="|".join("---" for _ in letters),
        blank=" | ".join(" " for _ in letters)), encoding="utf-8")  # fmt: skip
    return room


def reveal(episode: str) -> dict[str, str]:
    return json.loads((episode_dir(episode) / "voicetest" / ".answers.json").read_text(encoding="utf-8"))


def audition(episode: str, voice_ids: list[str]) -> list[Path]:
    """A short read from each candidate stock narrator, to choose the one that enters the blind test."""
    import os

    folder = episode_dir(episode)
    line, out = load_script(folder).line("l07"), []
    for n, voice_id in enumerate(voice_ids, 1):
        os.environ["KATHA_AUDITION"] = voice_id
        voice.voices()[f"audition-{n}"] = {**voice.voices()["stock"], "voice_env": "KATHA_AUDITION", "candidate": voice_id}
        out.append(voice.speak(folder, line, "en", f"audition-{n}", "", "", None).wav)
    return out
