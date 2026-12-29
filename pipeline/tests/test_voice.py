import shutil

import httpx
import pytest
import yaml
from fake_platforms import Platforms

from katha import state, voice, voicetest
from katha.media import RATE, write_wav
from katha.models import load_script
from katha.paths import episode_dir


@pytest.fixture
def studio(monkeypatch, tmp_path):
    """A fake ElevenLabs, a key, and a copy of the pilot folder to record into."""
    fake = Platforms()
    for name, value in {"KATHA_ELEVENLABS_API": fake.url, "ELEVENLABS_API_KEY": "k", "ELEVENLABS_VOICE_MINE": "my-voice",
                        "ELEVENLABS_VOICE_STOCK": "narrator"}.items():  # fmt: skip
        monkeypatch.setenv(name, value)
    folder = tmp_path / "ep001"
    folder.mkdir()
    shutil.copy(episode_dir("ep001") / "script.yaml", folder)
    fake.folder = folder
    yield fake
    fake.close()


def spend():
    return [(r["shot"], int(r["amount"]), r["status"]) for r in state.rows("SELECT * FROM spend ORDER BY id")]


def test_names_go_out_as_sounds_with_the_stress_mark_in_front(studio):
    line = load_script(studio.folder).line("l06")
    voice.speak(studio.folder, line, "en", "mine", "before", "after", None)
    sent = studio.speech[0]
    assert sent["model_id"] == "eleven_v4"
    assert sent["text"].startswith("[Low, urgent voice] He asked one thing.")
    assert '"/jʊˈdɪʃtɪɹə/" learns' in sent["text"] and "Yudhishthira" not in sent["text"]
    assert spend() == [("voice:l06:ELEVENLABS_VOICE_MINE", len(sent["text"]), "spent")]


def test_word_times_land_on_our_words_after_the_silence_is_trimmed(studio):
    line = load_script(studio.folder).line("l02")
    spoken = voice.speak(studio.folder, line, "en", "mine", "", "", None)
    assert [w.text for w in spoken.words] == line.text["en"].split()
    sent, direction = studio.speech[0]["text"], len("[Low, confiding voice] ")
    trimmed = 0.4 - 0.03  # all but a breath of the opening silence
    assert spoken.words[0].start == pytest.approx(0.4 + direction * 0.05 - trimmed, abs=0.03)
    place = sent.index('"/ˈkʊntiz/"')
    kunti = next(w for w in spoken.words if w.text == "Kunti's")
    assert kunti.start == pytest.approx(0.4 + place * 0.05 - trimmed, abs=0.03)
    assert spoken.words[-1].end <= spoken.seconds + 0.02


def test_a_second_render_does_not_pay_again(studio):
    line = load_script(studio.folder).line("l04")
    for _ in range(3):
        voice.speak(studio.folder, line, "en", "mine", "", "", None)
    assert len(studio.speech) == 1


def test_a_new_voice_id_records_again_instead_of_reusing_the_old_voice(studio, monkeypatch):
    line = load_script(studio.folder).line("l04")
    voice.speak(studio.folder, line, "en", "mine", "", "", None)
    monkeypatch.setenv("ELEVENLABS_VOICE_MINE", "my-second-voice")
    voice.speak(studio.folder, line, "en", "mine", "", "", None)
    assert len(studio.speech) == 2


def test_a_refused_request_costs_nothing_and_says_why(studio):
    studio.speech_error = 401
    line = load_script(studio.folder).line("l04")
    with pytest.raises(RuntimeError, match="no credits left"):
        voice.speak(studio.folder, line, "en", "mine", "", "", None)
    assert spend()[0][2] == "refunded"


def test_a_server_fault_stays_on_the_books_because_we_may_have_been_charged(studio):
    studio.speech_error = 500
    line = load_script(studio.folder).line("l04")
    with pytest.raises(httpx.HTTPStatusError):
        voice.speak(studio.folder, line, "en", "mine", "", "", None)
    assert spend()[0][2] == "reserved"


def test_without_a_key_nothing_is_sent(studio, monkeypatch):
    monkeypatch.delenv("ELEVENLABS_API_KEY")
    with pytest.raises(RuntimeError, match=".env"):
        voice.speak(studio.folder, load_script(studio.folder).line("l04"), "en", "mine", "", "", None)
    assert studio.speech == [] and spend() == []


def test_recording_a_line_again_replaces_the_old_take(studio, monkeypatch):
    monkeypatch.setattr(voice.align, "align", lambda wav, text, length: voice.align.fit(text, [], length))
    line, take = load_script(studio.folder).line("l04"), studio.folder / "audio" / "in-me" / "l04.wav"
    take.parent.mkdir(parents=True)
    lengths = []
    for seconds in (1.0, 2.0):
        write_wav(take, voice.np.full((int(seconds * RATE), 1), 0.2, voice.np.float32))
        lengths.append(voice.speak(studio.folder, line, "en", "me", "", "", None).seconds)
    assert lengths == pytest.approx([1.0, 2.0], abs=0.05)


def test_the_blind_test_hides_who_is_who(studio, monkeypatch):
    monkeypatch.setattr(voicetest, "episode_dir", lambda _: studio.folder)
    script = yaml.safe_load((studio.folder / "script.yaml").read_text())
    script["lines"] = [line for line in script["lines"] if line["id"] in ("l04", "l08")]  # two lines are enough here
    (studio.folder / "script.yaml").write_text(yaml.safe_dump(script, allow_unicode=True))
    room = voicetest.make("ep001", ["mine", "stock"])
    assert {p.name for p in room.iterdir()} == {"A.mp3", "B.mp3", "score.md", ".answers.json"}
    assert sorted(voicetest.reveal("ep001").values()) == ["mine", "stock"]
    shown = (room / "score.md").read_text() + "".join((room / f"{x}.mp3").read_bytes().decode("latin-1") for x in "AB")
    assert not any(word in shown.lower() for word in ("elevenlabs", "my-voice", "narrator", "title"))
    assert any("पर अगर" in s["text"] for s in studio.speech), "each voice should also read the Hindi line"
