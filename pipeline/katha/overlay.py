"""Lettering: the epic and fiction tags, title cards and thumbnails."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .paths import FONTS

GOLD, TEAL, INK, CREAM = (245, 196, 81), (90, 230, 220), (16, 12, 10), (255, 248, 236)
TAG_AT = (66, 276)  # below the app's own top strip, inside the 6% side margin; even, as video needs
TAG_TEXT = {False: "FROM THE EPIC", True: "WHAT IF · FICTION"}


@lru_cache(maxsize=32)
def cinzel(size: int, weight: int = 800) -> ImageFont.FreeTypeFont:
    font = ImageFont.truetype(str(FONTS / "cinzel" / "Cinzel-wght.ttf"), size)
    font.set_variation_by_axes([weight])
    return font


def spaced(draw: ImageDraw.ImageDraw, xy: tuple[float, float], text: str, font, fill, gap: float) -> float:
    """Draw text with extra letter spacing; returns the width used."""
    x, y = xy
    for letter in text:
        draw.text((x, y), letter, font=font, fill=fill)
        x += draw.textlength(letter, font=font) + gap
    return x - gap - xy[0]


def tag(fiction: bool) -> Image.Image:
    """The small label that says whether you are watching the epic or our invention."""
    colour, text, font, gap = TEAL if fiction else GOLD, TAG_TEXT[fiction], cinzel(33), 2.2
    ruler = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    width = sum(ruler.textlength(c, font=font) + gap for c in text)
    w, h = int(width + 104) // 2 * 2, 72
    image = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((1, 1, w - 2, h - 2), radius=36, fill=(*INK, 188), outline=(*colour, 255), width=3)
    cx, cy = 42, h // 2
    if fiction:  # a road that splits
        draw.line((cx - 13, cy + 13, cx, cy, cx, cy - 15), fill=colour, width=4, joint="curve")
        draw.line((cx, cy, cx + 13, cy - 13), fill=colour, width=4)
    else:  # a sun
        draw.ellipse((cx - 7, cy - 7, cx + 7, cy + 7), fill=colour)
        for k in range(8):
            a = k * np.pi / 4
            draw.line((cx + 11 * np.cos(a), cy + 11 * np.sin(a), cx + 16 * np.cos(a), cy + 16 * np.sin(a)), colour, 3)
    box = font.getbbox("H")
    spaced(draw, (70, cy - (box[1] + box[3]) / 2), text, font, (*colour, 255), gap)
    return image


def wrap(text: str, font, width: int) -> list[str]:
    ruler, lines = ImageDraw.Draw(Image.new("L", (1, 1))), [""]
    for word in text.split():
        trial = f"{lines[-1]} {word}".strip()
        if ruler.textlength(trial, font=font) > width and lines[-1]:
            lines.append(word)
        else:
            lines[-1] = trial
    return lines


def lettering(text: str, size: tuple[int, int], font_size: int, colour, centre_y: float, small: str = "") -> Image.Image:
    """Centred title with a soft dark halo so it reads on any picture."""
    w, h = size
    font, note = cinzel(font_size, 900), cinzel(int(font_size * 0.42), 700)
    lines = wrap(text.upper(), font, int(w * 0.86))
    step = int(font_size * 1.16)
    top = int(h * centre_y - step * len(lines) / 2)
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    for i, line in enumerate(lines):
        draw.text((w / 2, top + step * i), line, font=font, fill=(*CREAM, 255), anchor="ma")
    if small:
        y = top + step * len(lines) + int(font_size * 0.45)
        draw.line((w / 2 - 90, y, w / 2 + 90, y), fill=(*colour, 255), width=4)
        draw.text((w / 2, y + 22), small.upper(), font=note, fill=(*colour, 255), anchor="ma")
    halo = layer.getchannel("A").filter(ImageFilter.GaussianBlur(18)).point(lambda a: min(215, int(a * 1.9)))
    shade = Image.merge("RGBA", (*(Image.new("L", size, c) for c in INK), halo))
    return Image.alpha_composite(shade, layer)


def thumbnail(picture: Path, text: str, out: Path, fiction: bool = False, size: tuple[int, int] = (1080, 1920)) -> Path:
    image = Image.open(picture).convert("RGB")
    scale = max(size[0] / image.width, size[1] / image.height)
    image = image.resize((round(image.width * scale), round(image.height * scale)), Image.LANCZOS)
    x, y = (image.width - size[0]) // 2, (image.height - size[1]) // 2
    image = image.crop((x, y, x + size[0], y + size[1])).convert("RGBA")
    title = lettering(text, size, int(size[0] * 0.118), TEAL if fiction else GOLD, 0.70)
    Image.alpha_composite(image, title).convert("RGB").save(out, quality=92)
    return out
