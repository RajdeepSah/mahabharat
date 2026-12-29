"""The public description, written from the script so sources and changes are always listed."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from ..models import Basis, Script
from .base import Package, digest


def sources(script: Script) -> str:
    """ "Adi Parva 138; Udyoga Parva 140, 141" """
    found: dict[str, set[int]] = defaultdict(set)
    for line in script.lines:
        for source in line.sources:
            found[source.parva].add(source.section)
    return "; ".join(f"{parva} Parva {', '.join(map(str, sorted(found[parva])))}" for parva in sorted(found))


def write(script: Script, lang: str = "en") -> str:
    changes = [line.change for line in script.lines if line.basis is Basis.ADAPTED]
    ours = [f"“{line.text[lang]}”" for line in script.lines if line.basis is Basis.FICTION]
    parts = [script.description.strip(), f"FROM THE EPIC (gold tag)\n{sources(script)}"]
    if changes:
        parts.append("WHAT WE CHANGED\n" + "\n".join(f"• {c}" for c in changes))
    if ours:
        parts.append("OUR FICTION (teal tag)\n" + "\n".join(f"• {o}" for o in ours))
    parts.append(f"Pictures, motion and voice were made with AI tools.\nText source: {script.translation}.")
    parts.append(" ".join("#" + "".join(w.capitalize() for w in tag.split()) for tag in script.tags[:4]))
    return "\n\n".join(parts)


def package(script: Script, video: Path, lang: str = "en", thumbnail: Path | None = None) -> Package:
    return Package(script.id, script.title, write(script, lang), script.tags, video, digest(video), thumbnail)
