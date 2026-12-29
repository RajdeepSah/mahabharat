from pathlib import Path

import numpy as np
import pytest

from katha import align, captions, voice
from katha.models import Script, ShotList
from katha.render import label_guard
from katha.timeline import Spoken, Timeline, Word, build

SOURCE = [{"ref": "Udyoga 140", "quote": "x"}]


def say(text, pace=0.4):
    words = [Word(w, i * pace, (i + 1) * pace - 0.05) for i, w in enumerate(text.split())]
    return Spoken(Path("x.wav"), words[-1].end, words)


def film(*shots, pace=0.4):
    script = Script(id="t", title="t", hook="t", series="t", translation="t", tail=2, lines=[
        {"id": "a", "basis": "epic", "sources": SOURCE, "text": {"en": "Karna stood on the moving chariot at dawn."}},
        {"id": "b", "basis": "fiction", "text": {"en": "But what if he had stayed?"}},
    ])  # fmt: skip
    listing = ShotList(episode="t", look="gold", shots=list(shots))
    return script, listing, build(script, listing, {line.id: say(line.text["en"], pace) for line in script.lines})


ONE, TWO, THREE = ({"id": "s1", "at": "a", "basis": "epic"}, {"id": "s2", "at": "a/moving", "basis": "epic"},
                   {"id": "s3", "at": "b", "basis": "fiction"})  # fmt: skip


def test_cuts_land_on_the_spoken_word_for_any_voice():
    for pace in (0.4, 0.7):
        _, _, timeline = film(ONE, TWO, THREE, pace=pace)
        moving = next(w for w in timeline.lines[0].words if w.text == "moving")
        assert timeline.shots[1].start == pytest.approx(moving.start - 0.08, abs=1 / 24)


def test_shots_fill_the_film_without_gaps():
    _, _, timeline = film(ONE, TWO, THREE)
    assert timeline.shots[0].first == 0
    assert all(a.last == b.first for a, b in zip(timeline.shots, timeline.shots[1:], strict=False))


def test_an_epic_shot_may_not_run_into_fiction():
    with pytest.raises(ValueError, match="labelled epic but plays over fiction"):
        film(ONE, {"id": "s2", "at": "a/moving", "basis": "epic"}, {"id": "s3", "at": "b/stayed", "basis": "fiction"})


def test_the_guard_refuses_fiction_without_a_tag(monkeypatch):
    script, shots, timeline = film(ONE, TWO, THREE)
    label_guard(script, shots, timeline)
    monkeypatch.setattr(Timeline, "spans", lambda self, fiction: [])
    with pytest.raises(RuntimeError, match="fiction but would play without its tag"):
        label_guard(script, shots, timeline)


def test_misheard_names_still_get_a_time_between_their_neighbours():
    heard = [("If", 0.0, 0.2), ("you", 0.3, 0.4), ("fish", 0.4, 0.7), ("tira", 0.7, 0.9), ("learns", 1.0, 1.4), ("this", 1.5, 1.8)]
    words = align.fit("If Yudhishthira learns this", heard, 2.0)
    assert [w.text for w in words] == ["If", "Yudhishthira", "learns", "this"]
    assert 0.2 <= words[1].start < words[1].end <= 1.0 and words[2].start == 1.0


def test_a_sentence_starts_where_the_sound_does():
    late = [Word("side.", 1.0, 1.9), Word("Krishna", 2.6, 2.7), Word("came.", 2.7, 3.0)]
    fixed = align.snap(late, [(1.5, 2.1)])
    assert (fixed[0].end, fixed[1].start) == (1.5, 2.1)


def test_silences_are_found():
    rate, tone = 16_000, np.sin(np.arange(16_000) / 5).astype(np.float32)
    gaps = align.pauses(np.concatenate([tone, np.zeros(8000, np.float32), tone]), rate)
    assert gaps == [(pytest.approx(1.0, abs=0.02), pytest.approx(1.5, abs=0.02))]


def test_captions_stay_short_and_do_not_end_on_small_words():
    text = "The five men you came to fight are your brothers."
    groups = [" ".join(w.text for w in g) for g in captions.chunks(say(text).words)]
    assert " ".join(groups) == text
    assert all(len(g) <= captions.MAX_CHARS for g in groups)
    assert not any(g.split()[-1] in ("the", "are", "to") for g in groups)


def test_times_are_written_the_way_ass_wants():
    assert captions.stamp(3725.456) == "1:02:05.46"


def test_letter_times_become_word_times():
    text = "Hide this."
    letters = {"characters": list(text), "character_start_times_seconds": [i / 10 for i in range(10)],
               "character_end_times_seconds": [(i + 1) / 10 for i in range(10)]}  # fmt: skip
    assert voice.words_from_letters(text, text, 0, letters) == [Word("Hide", 0.0, 0.4), Word("this.", 0.5, 1.0)]
