"""The inspector must be able to fail. Each test hands it a small film with one thing wrong."""

from pathlib import Path

import pytest

from katha import overlay, qc
from katha.media import ffmpeg
from katha.models import Shot
from katha.timeline import PlacedShot, Timeline

FILM = Timeline([], [
    PlacedShot(Shot(id="s1", at="a", basis="epic"), 0, 28),
    PlacedShot(Shot(id="s2", at="b", basis="fiction"), 28, 56),
])  # fmt: skip


@pytest.fixture(scope="module")
def films(tmp_path_factory) -> dict[str, Path]:
    room = tmp_path_factory.mktemp("films")
    for fiction in (False, True):
        overlay.tag(fiction).save(room / f"{fiction}.png")
    x, y = overlay.TAG_AT
    swap = f"between(t,{28 / 24:.3f},9)"
    made = {}
    for name, second_tag, base, volume in (
        ("good", swap, "color=0x553322", "0.1"),
        ("untagged", "0", "color=0x553322", "0.1"),
        ("dark", swap, "color=black", "1"),
    ):
        made[name] = room / f"{name}.mp4"
        ffmpeg("-v", "error", "-f", "lavfi", "-i", f"{base}:s=1080x1920:r=24:d=2.34", "-f", "lavfi", "-i", "sine=440:r=48000:d=2.34",
               "-i", room / "False.png", "-i", room / "True.png", "-filter_complex",
               f"[0][2]overlay={x}:{y}:enable='lt(t,{28 / 24 - 0.02:.3f})'[a];[a][3]overlay={x}:{y}:enable='{second_tag}'[v];[1]volume={volume}[s]",
               "-map", "[v]", "-map", "[s]", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac", made[name])  # fmt: skip
    return made


def test_a_correct_film_passes_the_tag_check(films):
    assert qc.check_tags(films["good"], FILM).ok


def test_fiction_without_its_tag_is_caught(films):
    result = qc.check_tags(films["untagged"], FILM)
    assert not result.ok
    assert "s2" in result.detail and "s1" not in result.detail


def test_the_wrong_tag_is_caught(films):
    swapped = Timeline([], [FILM.shots[0], PlacedShot(Shot(id="s2", at="b", basis="epic"), 28, 56)])
    assert not qc.check_tags(films["good"], swapped).ok


def test_black_gaps_length_and_loudness_are_caught(films):
    assert not qc.check_black(films["dark"]).ok
    assert qc.check_black(films["good"]).ok
    assert not qc.check_length(films["good"]).ok
    assert not qc.check_loudness(films["good"]).ok
