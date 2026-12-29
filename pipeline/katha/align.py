"""Find when each word of a known script is spoken. Whisper listens; the script supplies the spelling."""

from __future__ import annotations

import gc
from difflib import SequenceMatcher
from functools import lru_cache
from pathlib import Path

import numpy as np

from .media import decode
from .paths import MODELS
from .timeline import Word, plain

Heard = tuple[str, float, float]


@lru_cache(maxsize=1)
def _model():
    from faster_whisper import WhisperModel  # slow to import, so only when needed

    return WhisperModel(str(MODELS / "whisper"), device="cpu", compute_type="int8", cpu_threads=6)


def release() -> None:
    _model.cache_clear()
    gc.collect()


def listen(audio: Path, hint: str = "") -> list[Heard]:
    samples = decode(audio, rate=16_000)[:, 0]  # our own decoder; the library's breaks with newer PyAV
    segments, _ = _model().transcribe(
        samples, language="en", word_timestamps=True, beam_size=5, initial_prompt=hint or None,
        condition_on_previous_text=False,
    )  # fmt: skip
    return [(w.word.strip(), w.start, w.end) for s in segments for w in s.words or []]


def fit(script: str, heard: list[Heard], seconds: float) -> list[Word]:
    """Give every script word a time. Words Whisper misheard (mostly names) share the gap between good ones."""
    words = script.split()
    a, b = [plain(w) for w in words], [plain(w) for w, _, _ in heard]
    times: list[tuple[float, float] | None] = [None] * len(words)
    for block in SequenceMatcher(a=a, b=b, autojunk=False).get_matching_blocks():
        for k in range(block.size):
            times[block.a + k] = heard[block.b + k][1:]

    speech_start = heard[0][1] if heard else 0.0
    speech_end = min(seconds, heard[-1][2]) if heard else seconds
    i = 0
    while i < len(words):
        if times[i] is not None:
            i += 1
            continue
        j = i
        while j < len(words) and times[j] is None:
            j += 1
        left = times[i - 1][1] if i else speech_start
        right = times[j][0] if j < len(words) else speech_end
        right = max(right, left + 0.08 * (j - i))
        weights = [len(a[k]) + 1.5 for k in range(i, j)]
        clock = left
        for k, weight in zip(range(i, j), weights, strict=True):
            step = (right - left) * weight / sum(weights)
            times[k] = (clock, clock + step)
            clock += step
        i = j

    out, last = [], 0.0
    for text, (start, end) in zip(words, times, strict=True):  # type: ignore[misc]
        start = max(start, last)
        end = max(end, start + 0.05)
        out.append(Word(text, round(start, 3), round(end, 3)))
        last = start + 0.02
    return out


def pauses(samples: np.ndarray, rate: int, shortest: float = 0.16) -> list[tuple[float, float]]:
    """Silent stretches inside a recording, as (start, end) in seconds."""
    hop = rate // 100
    level = np.sqrt((samples[: len(samples) // hop * hop].reshape(-1, hop) ** 2).mean(axis=1))
    quiet = np.concatenate([[False], level < 0.02 * max(1e-4, level.max()), [False]])
    turns = np.flatnonzero(quiet[1:] != quiet[:-1])
    found = [(a / 100, b / 100) for a, b in zip(turns[::2], turns[1::2], strict=True)]
    return [(a, b) for a, b in found if b - a >= shortest and a > 0 and b < len(level) / 100]


def snap(words: list[Word], silences: list[tuple[float, float]]) -> list[Word]:
    """Whisper tends to start a sentence late. Move each sentence's first word to where the sound begins."""
    out = list(words)
    for i in range(1, len(out)):
        if out[i - 1].text.rstrip("\"'”’")[-1:] not in ".!?।" or not silences:
            continue
        a, b = min(silences, key=lambda gap: abs(gap[1] - out[i].start))
        if abs(b - out[i].start) <= 0.9 and b > out[i - 1].start + 0.05:
            out[i - 1] = Word(out[i - 1].text, out[i - 1].start, round(max(out[i - 1].start + 0.05, a), 3))
            out[i] = Word(out[i].text, round(b, 3), round(max(out[i].end, b + 0.05), 3))
    return out


def align(audio: Path, script: str, seconds: float) -> list[Word]:
    words = fit(script, listen(audio, hint=script), seconds)
    return snap(words, pauses(decode(audio, rate=16_000)[:, 0], 16_000))
