"""Narration. Each line is its own file, cached by its words and settings, so an edit re-records one line."""

from __future__ import annotations

import base64
import hashlib
import json
import os
import re
from functools import lru_cache
from pathlib import Path

import httpx
import numpy as np
import soundfile as sf
import yaml

from . import align, budget
from .media import RATE, decode, write_wav
from .models import Line, Script
from .paths import CONFIG, MODELS
from .timeline import Spoken, Word

API = "https://api.elevenlabs.io"


@lru_cache(maxsize=1)
def voices() -> dict:
    return yaml.safe_load((CONFIG / "voices.yaml").read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def names() -> dict[str, dict[str, str]]:
    return yaml.safe_load((CONFIG / "pronunciation.yaml").read_text(encoding="utf-8"))


def _name_pattern() -> re.Pattern:
    return re.compile(r"\b(" + "|".join(sorted(names(), key=len, reverse=True)) + r")\b('s)?")


@lru_cache(maxsize=1)
def _kokoro():
    from kokoro_onnx import Kokoro  # slow to import, so only when needed

    folder = MODELS / "kokoro"
    return Kokoro(str(folder / "kokoro-v1.0.int8.onnx"), str(folder / "voices-v1.0.bin"))


def phonemes(text: str, lang: str = "en-us") -> str:
    """The text as sounds, with our own pronunciation for every name in the epic."""
    out, at = "", 0
    for name in _name_pattern().finditer(text):
        out += _sounds(text[at : name.start()], lang)
        out += names()[name.group(1)]["ipa"] + ("z" if name.group(2) else "")
        at = name.end()
    return (out + _sounds(text[at:], lang)).strip()


def _sounds(text: str, lang: str) -> str:
    """Plain words to sounds, keeping the space on either side so names join up correctly."""
    if not re.search(r"\w", text):
        return text
    left, right = text[: len(text) - len(text.lstrip())], text[len(text.rstrip()) :]
    return left + _kokoro().tokenizer.phonemize(text, lang) + right


def sentences(text: str) -> list[str]:
    return re.findall(r"[^.!?।]+[.!?।]+[\"'”’]*", text) or [text]


def textbook(ipa: str) -> str:
    """Kokoro puts the stress mark before the vowel; dictionaries, and ElevenLabs, put it before the syllable."""
    vowels = "aeiouɑɐəɛɪʊʌɔæɜː"
    for mark in "ˈˌ":
        at = ipa.find(mark)
        if at > 0:
            start = at
            while start and ipa[start - 1] not in vowels:
                start -= 1
            start = start if start == 0 else max(start, at - 1)  # inside a word, only the last consonant moves
            ipa = ipa[:start] + mark + ipa[start:at] + ipa[at + 1 :]
    return ipa


def directed(text: str, cfg: dict, delivery: str = "") -> tuple[str, int]:
    """What we send to ElevenLabs v4, and how many characters at the front are stage direction, not script."""

    def name(m: re.Match) -> str:
        entry, own = names()[m.group(1)], m.group(2)
        if cfg.get("names", "ipa") == "ipa":  # v4 reads sounds written between slashes
            return f'"/{textbook(entry["ipa"])}{"z" if own else ""}/"'
        return entry["say"] + (own or "") if cfg["names"] == "say" else m.group()

    direction = f"[{delivery}] " if delivery and cfg.get("directions", True) else ""
    return direction + _name_pattern().sub(name, text), len(direction)


def _say_kokoro(text: str, cfg: dict) -> np.ndarray:
    """Sentence by sentence, with a storyteller's pause between them."""
    parts = []
    for sentence in sentences(text):
        audio, rate = _kokoro().create(phonemes(sentence), cfg["voice"], cfg.get("speed", 1.0), is_phonemes=True)
        parts += [_tidy(_to_48k(audio, rate))[0], np.zeros(int(cfg.get("pause", 0.3) * RATE), dtype=np.float32)]
    return np.concatenate(parts[:-1])


def _to_48k(audio: np.ndarray, rate: int) -> np.ndarray:
    n = round(len(audio) * RATE / rate)
    spectrum = np.fft.rfft(audio)
    wide = np.zeros(n // 2 + 1, dtype=complex)
    wide[: len(spectrum)] = spectrum[: len(wide)]
    return (np.fft.irfft(wide, n) * n / len(audio)).astype(np.float32)


def words_from_letters(text: str, spoken: str, skip: int, letters: dict | None) -> list[Word]:
    """ElevenLabs reports a time for every character it was sent; join them back into the script's own words."""
    if not letters or "".join(letters["characters"]) != spoken:
        return []
    starts, ends = letters["character_start_times_seconds"], letters["character_end_times_seconds"]
    pieces = list(re.compile(r"\S+").finditer(spoken, skip))
    if len(pieces) != len(text.split()):
        return []
    return [Word(word, starts[p.start()], ends[p.end() - 1]) for word, p in zip(text.split(), pieces, strict=True)]


def _say_elevenlabs(line: Line, text: str, cfg: dict, episode: str, before: str, after: str, client: httpx.Client):
    key = os.environ.get("ELEVENLABS_API_KEY")
    voice_id = os.environ.get(cfg["voice_env"], "")
    if not key or not voice_id:
        raise RuntimeError(f"Put ELEVENLABS_API_KEY and {cfg['voice_env']} in the .env file first")
    spoken, skip = directed(text, cfg, line.delivery)
    with budget.paid(episode, f"voice:{line.id}:{cfg['voice_env']}", "voice/elevenlabs", len(spoken)) as entry:
        reply = client.post(
            f"{os.environ.get('KATHA_ELEVENLABS_API', API)}/v1/text-to-speech/{voice_id}/with-timestamps",
            params={"output_format": "mp3_44100_128"}, headers={"xi-api-key": key}, timeout=120,
            json={"text": spoken, "model_id": cfg["model"], "voice_settings": cfg.get("settings", {}),
                  "previous_text": before or None, "next_text": after or None, "seed": cfg.get("seed", 108)},
        )  # fmt: skip
        if 400 <= reply.status_code < 500:  # refused before any work was done, so nothing was charged
            budget.refund(entry, f"refused by ElevenLabs, {reply.status_code}")
            raise RuntimeError(f"ElevenLabs refused line {line.id} ({reply.status_code}): {reply.text[:300]}")
        reply.raise_for_status()
    body = reply.json()
    return base64.b64decode(body["audio_base64"]), words_from_letters(text, spoken, skip, body.get("alignment"))


def _tidy(audio: np.ndarray) -> tuple[np.ndarray, float]:
    """Trim silence at both ends to a breath, and fade the edges so joins never click. Also says how much came off the front."""
    loud, cut = np.abs(audio) > 0.012 * max(0.05, float(np.abs(audio).max())), 0
    if loud.any():
        first, last = int(np.argmax(loud)), len(loud) - int(np.argmax(loud[::-1]))
        cut = max(0, first - int(0.03 * RATE))
        audio = audio[cut : last + int(0.09 * RATE)].copy()
    fade = min(len(audio) // 2, int(0.008 * RATE))
    ramp = np.linspace(0, 1, fade, dtype=np.float32)
    audio[:fade] *= ramp
    audio[-fade:] *= ramp[::-1]
    return audio, cut / RATE


def _key(text: str, cfg: dict, delivery: str, own: Path | None) -> str:
    """Changes whenever the recording would: other words, settings or direction, another voice, a new take of yours."""
    parts = [text, cfg, {n: v for n, v in names().items() if n in text}]
    if cfg["engine"] == "elevenlabs":
        parts += [delivery, os.environ.get(cfg["voice_env"], "")]
    if own:
        parts += [own.name, own.stat().st_size, own.stat().st_mtime_ns]
    return hashlib.sha256(json.dumps(parts, sort_keys=True).encode()).hexdigest()[:12]


def _own_file(folder: Path, line: Line, lang: str, cfg: dict) -> Path | None:
    """Your own reading, or a take made in the Higgsfield connector: l01.wav, or l08-hi.wav for Hindi."""
    if cfg["engine"] != "files":
        return None
    stem = line.id if lang == "en" else f"{line.id}-{lang}"
    found = sorted((folder / "audio" / cfg["folder"]).glob(f"{stem}.*"))
    if not found:
        raise FileNotFoundError(f"Missing {folder / 'audio' / cfg['folder'] / stem}.wav")
    return found[0]


def release() -> None:
    """Let go of the voice and listening models; drawing needs the memory."""
    _kokoro.cache_clear()
    align.release()


def speak(folder: Path, line: Line, lang: str, voice: str, before: str, after: str, client: httpx.Client | None) -> Spoken:
    cfg, text = voices()[voice], line.text[lang]
    home, own = folder / "audio" / voice / lang, _own_file(folder, line, lang, cfg)
    wav = home / f"{line.id}-{_key(text, cfg, line.delivery, own)}.wav"
    times = wav.with_suffix(".json")
    words: list[Word] | None = None
    if not wav.exists():
        if cfg["engine"] == "kokoro":
            audio = _say_kokoro(text, cfg)
        elif cfg["engine"] == "elevenlabs":
            mp3, words = _say_elevenlabs(line, text, cfg, folder.name, before, after, client or httpx.Client())
            home.mkdir(parents=True, exist_ok=True)
            wav.with_suffix(".mp3").write_bytes(mp3)  # paid for, so keep the original
            audio = decode(wav.with_suffix(".mp3"))[:, 0]
        elif own:
            audio = decode(own)[:, 0]
        else:
            raise ValueError(f"Unknown voice engine '{cfg['engine']}'")
        audio, cut = _tidy(audio)
        write_wav(wav, audio)
        words = [Word(w.text, max(0.0, w.start - cut), w.end - cut) for w in words or []] or None
    length = sf.info(wav).duration
    if words is None and times.exists():
        words = [Word(**w) for w in json.loads(times.read_text(encoding="utf-8"))]
    if words is None:  # the small local listener only knows English; other languages get even spacing
        words = align.align(wav, text, length) if lang == "en" else align.fit(text, [], length)
    times.write_text(json.dumps([w.__dict__ for w in words], ensure_ascii=False), encoding="utf-8")
    return Spoken(wav, length, words)


def speak_all(folder: Path, script: Script, lang: str, voice: str, client: httpx.Client | None = None) -> dict[str, Spoken]:
    if voice not in voices():
        raise ValueError(f"No voice called '{voice}' in config/voices.yaml. There are: {', '.join(voices())}")
    texts = [*script.text(lang), ""]
    return {
        line.id: speak(folder, line, lang, voice, texts[i - 1] if i else "", texts[i + 1], client)
        for i, line in enumerate(script.lines)
    }
