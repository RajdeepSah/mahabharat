"""Word-by-word captions as an ASS file, which ffmpeg burns in."""

from __future__ import annotations

import itertools
from pathlib import Path

from .models import Basis
from .timeline import Timeline, Word, plain

# Kept clear of the app buttons: Reels and Shorts both cover the bottom third and the top strip.
CENTRE_X, CENTRE_Y = 540, 1150
MAX_WORDS, MAX_CHARS = 4, 21
WEAK = {
    "a", "an", "the", "to", "of", "on", "in", "at", "by", "for", "and", "but", "or", "if", "as", "is", "are", "was", "were", "be",
    "will", "would", "he", "she", "it", "they", "his", "her", "its", "my", "your", "i", "you", "who",
}  # fmt: skip
GOLD, TEAL = "51C4F5", "DCE65A"  # ASS wants blue-green-red

HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Spoken,Mukta ExtraBold,100,&H00F2F8FF,&H00F2F8FF,&H00100C0A,&H8C000000,0,0,0,0,100,100,0,0,1,6,3,5,90,90,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def stamp(seconds: float) -> str:
    cs = max(0, round(seconds * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def chunks(words: list[Word]) -> list[list[Word]]:
    """Short groups that break where a reader would: at punctuation, and never after a small word if it can be helped."""
    groups, phrase = [], []
    for word in words:
        phrase.append(word)
        if word.text.rstrip("\"'”’")[-1:] in ".,!?;:।":
            groups += split_phrase(phrase)
            phrase = []
    return groups + (split_phrase(phrase) if phrase else [])


def split_phrase(words: list[Word]) -> list[list[Word]]:
    """The cheapest way to cut one phrase, trying every cut. Phrases are short, so this is instant."""
    best: list[tuple[float, list[int]]] = [(0.0, [])]
    for end in range(1, len(words) + 1):
        options = []
        for start in range(max(0, end - MAX_WORDS), end):
            text = [w.text for w in words[start:end]]
            width = len(" ".join(text))
            if width > MAX_CHARS and len(text) > 1:
                continue
            cost = 1.0 + ((width - 14) / 9) ** 2
            if end < len(words) and plain(text[-1]) in WEAK:
                cost += 2.5
            if len(text) == 1 and len(words) > 1:
                cost += 1.2
            options.append((best[start][0] + cost, [*best[start][1], end]))
        best.append(min(options))
    cuts = [0, *best[-1][1]]
    return [words[a:b] for a, b in itertools.pairwise(cuts)]


def events(timeline: Timeline) -> list[str]:
    out = []
    for i, line in enumerate(timeline.lines):
        colour = TEAL if line.basis is Basis.FICTION else GOLD
        limit = timeline.lines[i + 1].start if i + 1 < len(timeline.lines) else timeline.seconds
        groups = chunks(line.words)
        for g, group in enumerate(groups):
            until = groups[g + 1][0].start if g + 1 < len(groups) else min(limit, group[-1].end + 0.35)
            for w, word in enumerate(group):
                start = word.start
                end = group[w + 1].start if w + 1 < len(group) else until
                text = " ".join(
                    f"{{\\c&H{colour}&}}{x.text}{{\\c&HF2F8FF&}}" if k == w else x.text for k, x in enumerate(group)
                )
                pop = "\\fscx92\\fscy92\\t(0,90,\\fscx100\\fscy100)" if w == 0 else ""
                out.append(
                    f"Dialogue: 0,{stamp(start)},{stamp(end)},Spoken,,0,0,0,,{{\\pos({CENTRE_X},{CENTRE_Y}){pop}}}{text}"
                )
    return out


def write(timeline: Timeline, path: Path) -> Path:
    path.write_text(HEADER + "\n".join(events(timeline)) + "\n", encoding="utf-8")
    return path
