"""Checks that need no rendering: sources, labels, wording and continuity."""

from __future__ import annotations

import re

from . import book, prompts, voice
from .models import Basis, Script, ShotList


def check_sources(script: Script) -> list[str]:
    """Every quote must exist, word for word, in the section it cites."""
    problems = []
    for line in script.lines:
        for source in line.sources:
            try:
                found = book.contains(source.parva, source.section, source.quote)
            except KeyError as missing:
                problems.append(f"line {line.id}: {missing.args[0]}")
                continue
            if not found:
                problems.append(f"line {line.id}: quote not found in {source.ref}: “{source.quote}”")
    return problems


def check_labels(script: Script, shots: ShotList) -> list[str]:
    problems = []
    basis = {line.id: line.basis for line in script.lines}
    for shot in shots.shots:
        if shot.line_id not in basis:
            problems.append(f"shot {shot.id}: there is no line '{shot.line_id}'")
        elif (basis[shot.line_id] is Basis.FICTION) != (shot.basis is Basis.FICTION):
            problems.append(f"shot {shot.id} is labelled {shot.basis}, but line {shot.line_id} is {basis[shot.line_id]}")
    order = [line.id for line in script.lines]
    places = [order.index(s.line_id) for s in shots.shots if s.line_id in order]
    if places != sorted(places):
        problems.append("shots are not in the same order as the script")
    uncovered = [line for line in order if line not in {s.line_id for s in shots.shots}]
    if uncovered:
        problems.append(f"no shot starts on line {', '.join(uncovered)}")
    return problems


def check_continuity(shots: ShotList) -> list[str]:
    """Each character's 'never' list, applied to the prompts we are about to pay for."""
    cast, problems = prompts.cast(), []
    for shot in shots.shots:
        prompt = f"{shot.prompt} {shot.animate}".lower()
        for name in shot.characters:
            if name not in cast:
                problems.append(f"shot {shot.id}: '{name}' is not in config/characters.yaml")
                continue
            for word in cast[name].get("never", []):
                if re.search(rf"\b{re.escape(word.lower())}", prompt):
                    problems.append(f"shot {shot.id}: {name} must not have '{word}' ({cast[name]['why']})")
    return problems


def check_wording(shots: ShotList) -> list[str]:
    """A name in a prompt summons a television actor's face, and two people need telling apart."""
    cast, problems = prompts.cast(), []
    names = re.compile(r"\b(" + "|".join(voice.names()) + r")\b", re.IGNORECASE)
    for shot in shots.shots:
        wording = " ".join(f"{shot.prompt} {shot.animate}".split())
        if found := names.search(wording):
            problems.append(f"shot {shot.id}: the prompt names '{found.group()}'. Describe them instead")
        known = [cast[c] for c in shot.characters if c in cast]
        if shot.prompt and len(known) > 1:
            for person in known:
                if person["called"].lower() not in wording.lower():
                    problems.append(f"shot {shot.id}: more than one person, so the prompt must say '{person['called']}'")
        if shot.kind == "video" and not shot.animate:
            problems.append(f"shot {shot.id} is video but does not say what moves ('animate' is empty)")
    return problems


def check_all(script: Script, shots: ShotList) -> list[str]:
    return check_sources(script) + check_labels(script, shots) + check_continuity(shots) + check_wording(shots)
