import json

import pytest

from katha import cli, prompts, validate
from katha.models import load_shots
from katha.paths import ROOT, episode_dir


@pytest.fixture
def shots():
    return load_shots(episode_dir("ep001"))


def by_file(shots):
    return {r.makes: r for r in prompts.requests(shots)}


def test_every_file_is_asked_for_once_and_clips_come_after_their_first_frame(shots):
    order = [r.makes for r in prompts.requests(shots)]
    assert len(order) == len(set(order)) == 25  # 20 pictures and 5 clips
    for clip in (f for f in order if f.endswith(".mp4")):
        assert order.index(clip.replace(".mp4", ".png")) == order.index(clip) - 1


def test_reference_sheets_are_numbered_in_the_order_they_are_attached(shots):
    r = by_file(shots)["s02.png"]
    assert [i.split("/")[-2] for i in r.images] == ["karna", "krishna"]
    assert "Image 1 is the reference sheet for the man in the orange shawl." in r.prompt
    assert "Image 2 is the reference sheet for the dark-skinned man in yellow silk." in r.prompt
    assert "The dark-skinned man in yellow silk: natural, deep dark brown skin" in r.prompt
    assert all((ROOT / i).exists() for i in r.images)


def test_fiction_is_painted_teal_and_epic_gold(shots):
    made = by_file(shots)
    assert "Cold teal" in made["s19.png"].prompt and "Warm gold" not in made["s19.png"].prompt
    assert "Warm gold" in made["s01.png"].prompt and "Cold teal" not in made["s01.png"].prompt


def test_unapproved_people_are_flagged(shots, monkeypatch):
    people = prompts.cast()
    people["karna"]["approved"], people["krishna"]["approved"] = True, False
    monkeypatch.setattr(prompts, "cast", lambda: people)
    made = by_file(shots)
    assert made["s01.png"].waiting == [] and made["s02.png"].waiting == made["s19.mp4"].waiting == ["krishna"]


@pytest.mark.parametrize(("field", "words", "complaint"), [
    ("prompt", "Vertical shot of Karna on a chariot.", "names 'Karna'"),
    ("animate", "krishna leans in.", "names 'krishna'"),
    ("prompt", "Two men on a chariot.", "must say 'the man in the orange shawl'"),
], ids=["a name in a picture prompt", "a name in a video prompt", "two people nobody can tell apart"])  # fmt: skip
def test_risky_wording_is_caught(shots, field, words, complaint):
    setattr(next(s for s in shots.shots if s.id == "s19"), field, words)
    assert any(complaint in p for p in validate.check_wording(shots))


def test_the_command_prints_what_a_script_can_read(capsys):
    assert cli.main(["prompts", "ep001", "--shot", "s09", "--json"]) == 0
    assert [r["makes"] for r in json.loads(capsys.readouterr().out)] == ["s09.png", "s09.mp4"]
