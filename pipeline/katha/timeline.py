"""Turn real voice durations into shot times. Change the voice and every cut moves with it."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from .models import Basis, Script, Shot, ShotList

FPS = 24
LEAD = 0.15  # seconds of picture before the first word
SHORTEST, LONGEST = 1.0, 9.5  # seconds a shot may last


@dataclass(frozen=True)
class Word:
    text: str
    start: float
    end: float


@dataclass(frozen=True)
class Spoken:
    """One recorded line. Word times count from the start of its own file."""

    wav: Path
    seconds: float
    words: list[Word]


@dataclass(frozen=True)
class PlacedLine:
    id: str
    basis: Basis
    spoken: Spoken
    start: float

    @property
    def end(self) -> float:
        return self.start + self.spoken.seconds

    @property
    def words(self) -> list[Word]:
        return [Word(w.text, w.start + self.start, w.end + self.start) for w in self.spoken.words]


@dataclass(frozen=True)
class PlacedShot:
    shot: Shot
    first: int  # frame numbers, end not included
    last: int

    @property
    def start(self) -> float:
        return self.first / FPS

    @property
    def end(self) -> float:
        return self.last / FPS

    @property
    def frames(self) -> int:
        return self.last - self.first


@dataclass(frozen=True)
class Timeline:
    lines: list[PlacedLine]
    shots: list[PlacedShot]

    @property
    def frames(self) -> int:
        return self.shots[-1].last

    @property
    def seconds(self) -> float:
        return self.frames / FPS

    def spans(self, fiction: bool) -> list[tuple[float, float]]:
        """Stretches of time that carry the fiction tag, or the epic one."""
        spans: list[tuple[float, float]] = []
        for placed in self.shots:
            if (placed.shot.basis is Basis.FICTION) is not fiction:
                continue
            if spans and abs(spans[-1][1] - placed.start) < 1e-6:
                spans[-1] = (spans[-1][0], placed.end)
            else:
                spans.append((placed.start, placed.end))
        return spans


def plain(word: str) -> str:
    return re.sub(r"[\W_]+", "", word.lower())


def anchor(shot: Shot, lines: dict[str, PlacedLine]) -> float:
    if shot.line_id not in lines:
        raise ValueError(f"shot {shot.id}: there is no line '{shot.line_id}'")
    line = lines[shot.line_id]
    if shot.word is None:
        return line.start - 0.12 + shot.offset  # cut in the breath before the line
    wanted, _, nth = shot.word.partition("#")
    found = [w for w in line.words if plain(w.text) == plain(wanted)]
    index = int(nth or 1) - 1
    if index >= len(found):
        raise ValueError(f"shot {shot.id}: line {line.id} has no word '{shot.word}'")
    return found[index].start - 0.08 + shot.offset


def build(script: Script, shots: ShotList, spoken: dict[str, Spoken]) -> Timeline:
    lines, clock = [], LEAD
    for line in script.lines:
        lines.append(PlacedLine(line.id, line.basis, spoken[line.id], clock))
        clock = lines[-1].end + line.pause_after
    end = lines[-1].end + script.tail

    by_id = {line.id: line for line in lines}
    starts = [round(anchor(shot, by_id) * FPS) for shot in shots.shots]
    starts[0] = 0
    ends = [*starts[1:], round(end * FPS)]
    placed = [PlacedShot(shot, a, b) for shot, a, b in zip(shots.shots, starts, ends, strict=True)]
    timeline = Timeline(lines, placed)
    problems = check(timeline)
    if problems:
        raise ValueError("The shot list does not fit the voice:\n- " + "\n- ".join(problems))
    return timeline


def check(timeline: Timeline) -> list[str]:
    """Rules a cut must obey, including the one that matters most: fiction is always labelled."""
    problems = []
    for placed in timeline.shots:
        length = placed.end - placed.start
        if length < SHORTEST or length > LONGEST:
            problems.append(f"shot {placed.shot.id} lasts {length:.1f}s; keep it between {SHORTEST} and {LONGEST}s")
        for line in timeline.lines:
            overlap = min(line.end, placed.end) - max(line.start, placed.start)
            if overlap <= 0.25:
                continue
            if (line.basis is Basis.FICTION) != (placed.shot.basis is Basis.FICTION):
                problems.append(
                    f"shot {placed.shot.id} is labelled {placed.shot.basis} but plays over {line.basis} line {line.id}"
                )
    return problems
