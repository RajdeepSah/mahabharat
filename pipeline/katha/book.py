"""Split the public-domain translation into numbered sections. Plain code, no AI."""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path

from .paths import ROOT

RAW = ROOT / "research" / "source-text" / "raw"
INDEX = ROOT / "research" / "source-text" / "sections.jsonl"

PARVA = re.compile(r"^([A-Z][A-Z\-]+(?: [A-Z\-]+)?) PARVA$")
SECTION = re.compile(r"^SECTION ([IVXLCDM]+)\b")
ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}


@dataclass
class Section:
    parva: str
    number: int
    roman: str
    text: str

    @property
    def ref(self) -> str:
        return f"{self.parva.title()} {self.roman}"


def roman_to_int(numeral: str) -> int:
    values = [ROMAN[c] for c in numeral]
    return sum(-v if v < max(values[i:]) else v for i, v in enumerate(values))


def split(text: str) -> list[Section]:
    """Walk the file once. A section runs until the next SECTION or PARVA heading."""
    sections: list[Section] = []
    parva, roman, body = "", "", []

    def close() -> None:
        content = "\n".join(body).strip()
        if parva and roman and content:
            sections.append(Section(parva, roman_to_int(roman), roman, content))

    for line in text.splitlines():
        stripped = line.strip()
        if "*** END OF" in stripped:
            break
        heading = PARVA.match(stripped)
        number = SECTION.match(stripped)
        if heading and not heading.group(1).startswith("END"):
            close()
            parva, roman, body = heading.group(1), "", []
        elif number:
            close()
            roman, body = number.group(1), []
        else:
            body.append(line.rstrip())
    close()
    return sections


def build_index() -> int:
    """Read every raw volume and write one JSON object per section."""
    sections = [s for path in sorted(RAW.glob("*/*.txt")) for s in split(path.read_text(encoding="utf-8"))]
    with INDEX.open("w", encoding="utf-8") as out:
        for section in sections:
            out.write(json.dumps(asdict(section), ensure_ascii=False) + "\n")
    return len(sections)


def load_index(path: Path = INDEX) -> list[Section]:
    if not path.exists():
        raise FileNotFoundError("No section index yet. Run: katha book index")
    return [Section(**json.loads(line)) for line in path.read_text(encoding="utf-8").splitlines()]


def get(parva: str, number: int) -> Section:
    for section in load_index():
        if section.parva == parva.upper() and section.number == number:
            return section
    raise KeyError(f"{parva} section {number} is not in the index")


def flat(text: str) -> str:
    """Collapse line breaks and curly quotes so a quote can be matched wherever the book wraps it."""
    text = text.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"\s+", " ", text)


def contains(parva: str, number: int, quote: str) -> bool:
    return flat(quote).lower() in flat(get(parva, number).text).lower()


def search(*words: str) -> list[Section]:
    wanted = [w.lower() for w in words]
    return [s for s in load_index() if all(w in s.text.lower() for w in wanted)]
