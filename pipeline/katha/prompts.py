"""Turns a shot into the exact request for a picture or video model: the scene, who is who, and the show's style.

Style lives in config/look.yaml and people in config/characters.yaml, so changing either one changes every prompt.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

from .models import Basis, Shot, ShotList
from .paths import CONFIG


@dataclass(frozen=True)
class Request:
    shot: str
    makes: str  # file it should be saved as, inside the episode's assets folder
    prompt: str
    images: list[str]  # reference sheets for a picture, in the order the prompt numbers them; first frame for a video
    waiting: list[str]  # people whose design is not approved yet


def cast() -> dict[str, dict]:
    return yaml.safe_load((CONFIG / "characters.yaml").read_text(encoding="utf-8"))


def look() -> dict[str, str]:
    return {k: " ".join(v.split()) for k, v in yaml.safe_load((CONFIG / "look.yaml").read_text(encoding="utf-8")).items()}


def _line(text: str) -> str:
    return " ".join(text.split())


def picture(shot: Shot, colours: str, people: dict[str, dict], style: dict[str, str]) -> Request:
    """The painting: a still shot, or the first frame of a video shot."""
    who = [people[name] for name in shot.characters]
    sheets = [f"Image {n} is the reference sheet for {person['called']}." for n, person in enumerate(who, 1)]
    parts = [_line(shot.prompt)]
    if who:
        rules = [f"{person['called'].capitalize()}: {person['keep']}." for person in who]
        parts.append(" ".join([*sheets, style["references"], *rules]))
    parts.append(f"{style['paint']} {style[colours]} {style['layout']}")
    return Request(shot.id, str(Path(shot.asset).with_suffix(".png")), "\n\n".join(parts), [p["sheet"] for p in who],
                   [name for name in shot.characters if people[name]["approved"] is not True])  # fmt: skip


def movement(shot: Shot, style: dict[str, str], waiting: list[str]) -> Request:
    """The video made from that first frame. The picture already holds the style, so the words only describe motion."""
    frame = str(Path(shot.asset).with_suffix(".png"))
    return Request(shot.id, shot.asset, f"{_line(shot.animate)}\n\n{style['movement']}", [frame], waiting)


def requests(shots: ShotList) -> list[Request]:
    """Everything the episode still has to be asked for, once per file, in story order."""
    people, style, out, seen = cast(), look(), [], set()
    for shot in shots.shots:
        if not shot.asset or not shot.prompt or shot.asset in seen:
            continue  # the shot reuses a picture that another shot asks for
        seen.add(shot.asset)
        painted = picture(shot, "teal" if shot.basis is Basis.FICTION else shots.look, people, style)
        out.append(painted)
        if shot.kind == "video":
            out.append(movement(shot, style, painted.waiting))
    return out
