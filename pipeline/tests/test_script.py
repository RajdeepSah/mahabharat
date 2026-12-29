import pytest
from pydantic import ValidationError

from katha import cli, validate
from katha.models import Line, load_script, load_shots
from katha.paths import episode_dir


@pytest.fixture
def pilot():
    folder = episode_dir("ep001")
    return load_script(folder), load_shots(folder)


def test_the_real_pilot_passes_every_check(pilot):
    assert validate.check_all(*pilot) == []


def test_every_quote_in_the_scene_bank_is_real(capsys):
    assert cli.main(["scenes"]) == 0, capsys.readouterr().out


@pytest.mark.parametrize("bad", [
    {"basis": "epic"},
    {"basis": "adapted", "sources": [{"ref": "Udyoga 140", "quote": "x"}]},
    {"basis": "fiction", "sources": [{"ref": "Udyoga 140", "quote": "x"}]},
], ids=["epic without a source", "adapted without saying what changed", "fiction that cites a source"])  # fmt: skip
def test_dishonest_lines_are_rejected(bad):
    with pytest.raises(ValidationError):
        Line(id="l1", text={"en": "Hello."}, **bad)


def test_an_invented_quote_is_caught(pilot):
    script, _ = pilot
    script.lines[0].sources[0].quote = "Karna laughed and drew his sword"
    assert "quote not found in Udyoga 142" in validate.check_sources(script)[0]


def test_a_quote_from_the_wrong_section_is_caught(pilot):
    script, _ = pilot
    script.lines[0].sources[0].ref = "Udyoga 10"
    assert validate.check_sources(script)


def test_fiction_labelled_as_epic_is_caught(pilot):
    script, shots = pilot
    shots.shots[-1].basis = "epic"
    assert any("labelled epic, but line l08 is fiction" in p for p in validate.check_labels(script, shots))


def test_karna_cannot_get_his_armour_back(pilot):
    _, shots = pilot
    shots.shots[0].prompt += " He wears his golden armour."
    assert "gave the armour and earrings to Indra" in validate.check_continuity(shots)[0]
