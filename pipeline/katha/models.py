"""The two files a person edits (script.yaml, shots.yaml), as checked data."""

from __future__ import annotations

from enum import StrEnum
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator


class Basis(StrEnum):
    EPIC = "epic"  # the event and its substance are in the source text
    ADAPTED = "adapted"  # the event is in the source; we changed or condensed something
    FICTION = "fiction"  # ours


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Source(Strict):
    ref: str  # "Udyoga 140": parva and section number
    quote: str  # words copied from that section; `katha check` looks them up in the book

    @property
    def parva(self) -> str:
        return self.ref.rsplit(" ", 1)[0]

    @property
    def section(self) -> int:
        return int(self.ref.rsplit(" ", 1)[1])


class Line(Strict):
    id: str
    text: dict[str, str]
    basis: Basis
    speaker: str = "narrator"
    sources: list[Source] = []
    change: str | None = None  # what we altered; required when basis is "adapted"
    delivery: str = ""  # how to say it, for voices that take direction: "Low, urgent voice"
    pause_after: float = Field(0.35, ge=0, le=4)

    @model_validator(mode="after")
    def sourced(self) -> Line:
        if self.basis is Basis.FICTION and self.sources:
            raise ValueError(f"line {self.id}: a fiction line cannot cite a source")
        if self.basis is not Basis.FICTION and not self.sources:
            raise ValueError(f"line {self.id}: basis '{self.basis}' needs a source, or mark it fiction")
        if self.basis is Basis.ADAPTED and not self.change:
            raise ValueError(f"line {self.id}: basis 'adapted' must say what was changed")
        return self


class Script(Strict):
    id: str
    title: str
    hook: str
    series: str
    translation: str
    lines: list[Line]
    tail: float = Field(1.6, ge=0, le=6)  # silence held on the last picture
    description: str = ""
    tags: list[str] = []

    @model_validator(mode="after")
    def unique_ids(self) -> Script:
        ids = [line.id for line in self.lines]
        if len(ids) != len(set(ids)):
            raise ValueError("two script lines share an id")
        return self

    def line(self, line_id: str) -> Line:
        return next(line for line in self.lines if line.id == line_id)

    def text(self, lang: str) -> list[str]:
        missing = [line.id for line in self.lines if lang not in line.text]
        if missing:
            raise ValueError(f"no '{lang}' text for lines {', '.join(missing)}")
        return [line.text[lang] for line in self.lines]


Motion = Literal["push", "pull", "drift_left", "drift_right", "rise", "fall", "hold"]
Particles = Literal["none", "dust", "embers", "mist", "rain"]


class Shot(Strict):
    id: str
    at: str  # "l03" starts with the line; "l03/Radha" starts on that word
    basis: Basis
    kind: Literal["still", "video", "card"] = "still"
    asset: str | None = None  # file in the episode's assets folder
    picture: str = ""  # what we see, in one sentence
    prompt: str = ""  # what the image model is asked for
    animate: str = ""  # what the video model is asked for
    characters: list[str] = []
    motion: Motion = "push"
    strength: float = Field(1.0, ge=0, le=3)
    focus: tuple[float, float] = (0.5, 0.42)  # where the camera leans, 0..1 across and down
    zoom: float = Field(1.0, ge=1, le=2.2)  # start closer in, to get a second shot out of one picture
    particles: Particles = "none"
    flicker: float = Field(0.0, ge=0, le=1)  # firelight
    enter: Literal["cut", "fade", "flash", "fracture"] = "cut"
    offset: float = Field(0.0, ge=-1.5, le=1.5)
    sfx: list[str] = []
    text: str = ""  # wording for a card

    @property
    def line_id(self) -> str:
        return self.at.split("/", 1)[0]

    @property
    def word(self) -> str | None:
        return self.at.split("/", 1)[1] if "/" in self.at else None


class ShotList(Strict):
    episode: str
    look: str
    music: str | None = None
    shots: list[Shot]

    @model_validator(mode="after")
    def unique_ids(self) -> ShotList:
        ids = [shot.id for shot in self.shots]
        if len(ids) != len(set(ids)):
            raise ValueError("two shots share an id")
        return self


def load_script(folder: Path) -> Script:
    return Script.model_validate(yaml.safe_load((folder / "script.yaml").read_text(encoding="utf-8")))


def load_shots(folder: Path) -> ShotList:
    return ShotList.model_validate(yaml.safe_load((folder / "shots.yaml").read_text(encoding="utf-8")))
