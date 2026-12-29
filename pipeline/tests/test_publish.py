import httpx
import pytest
from fake_platforms import Platforms

from katha import autopilot, paths, state
from katha.models import load_script
from katha.paths import episode_dir
from katha.publish import base, describe, facebook, youtube
from katha.publish.base import Held


@pytest.fixture
def net(monkeypatch):
    fake = Platforms()
    for name, value in {
        "KATHA_YOUTUBE_API": fake.url, "KATHA_GOOGLE_TOKEN": f"{fake.url}/token", "KATHA_FACEBOOK_API": fake.url,
        "KATHA_FACEBOOK_UPLOAD": fake.url, "YOUTUBE_CLIENT_ID": "i", "YOUTUBE_CLIENT_SECRET": "s",
        "YOUTUBE_REFRESH_TOKEN": "r", "FACEBOOK_PAGE_ID": "77", "FACEBOOK_PAGE_TOKEN": "SECRET-TOKEN",
        "KATHA_ALLOW_LIVE": base.LIVE_WORDS,
    }.items():  # fmt: skip
        monkeypatch.setenv(name, value)
    monkeypatch.setattr(youtube, "CHUNK", 256 * 1024)
    yield fake
    fake.close()


@pytest.fixture
def client():
    with httpx.Client(timeout=5) as c:
        yield c


@pytest.fixture
def package(tmp_path, monkeypatch):
    monkeypatch.setattr(paths, "ROOT", tmp_path)
    video = tmp_path / "film.mp4"
    video.write_bytes(bytes(range(256)) * 4096)  # 1 MiB
    made = describe.package(load_script(episode_dir_real), video)
    state.set_episode("ep001", "review", file="film.mp4")
    autopilot.approve("ep001", edits=0)
    return made


episode_dir_real = episode_dir("ep001")
BOTH = pytest.mark.parametrize("module", [youtube, facebook], ids=["youtube", "facebook"])


def record(platform):
    found = state.rows("SELECT * FROM publications WHERE platform=?", (platform,))
    assert len(found) == 1
    return dict(found[0])


def uploads(net):
    return len(net.videos) + sum(r["state"] is not None for r in net.reels.values())


def let_the_lease_run_out():
    with state.write() as db:
        db.execute("UPDATE publications SET busy_until='2020-01-01T00:00:00+00:00'")


def test_ai_and_audience_labels_are_always_set(package):
    body = youtube.request(package)
    assert body["status"]["privacyStatus"] == "private"
    assert body["status"]["containsSyntheticMedia"] is True
    assert body["status"]["selfDeclaredMadeForKids"] is False
    assert body["paidProductPlacementDetails"] == {"hasPaidProductPlacement": False}
    assert facebook.request(package)["is_ai_generated"] == "true"
    assert facebook.request(package)["video_state"] == "DRAFT"


def test_the_description_separates_epic_from_fiction(package):
    text = package.description
    assert "Adi Parva 138; Udyoga Parva 140, 141, 142, 143" in text
    assert "WHAT WE CHANGED" in text
    assert "But what if he had stayed on the chariot?" in text.split("OUR FICTION")[1]
    assert "made with AI tools" in text


@pytest.mark.parametrize("platform", ["youtube", "facebook"])
def test_two_dry_runs_make_one_record_and_send_nothing(platform, package, net, monkeypatch):
    monkeypatch.setattr(paths, "episode_dir", lambda name: episode_dir_real)
    for _ in range(2):
        assert autopilot.publish("ep001", platform, live=False)[0] == "dry-run"
    assert record(platform)["status"] == "dry-run"
    assert net.requests == []


@pytest.mark.parametrize("missing", ["flag", "environment", "approval", "same file", "no pause"])
def test_every_safety_key_is_needed(missing, package, monkeypatch, tmp_path):
    monkeypatch.setenv("KATHA_ALLOW_LIVE", base.LIVE_WORDS)
    base.allow_live("ep001", package.sha256, True)  # with all keys present it passes
    if missing == "environment":
        monkeypatch.delenv("KATHA_ALLOW_LIVE")
    if missing == "approval":
        state.set_episode("ep001", "draft")
    if missing == "no pause":
        (tmp_path / "PAUSE").touch()
    with pytest.raises(Held):
        base.allow_live("ep001", "different" if missing == "same file" else package.sha256, missing != "flag")


@BOTH
def test_publishing_twice_uploads_once(module, package, net, client):
    first = module.publish(package, client)
    calls = len(net.requests)
    assert module.publish(package, client) == first
    assert len(net.requests) == calls
    assert uploads(net) == 1


@BOTH
def test_a_dropped_connection_resumes_where_it_stopped(module, package, net, client):
    net.drop_after = 600_000
    with pytest.raises(Held):
        module.publish(package, client)
    assert record(module.NAME)["status"] == "waiting"
    assert state.episode("ep001")["status"] == "approved"
    module.publish(package, client)
    sent = net.sessions["1"]["data"] if module is youtube else net.reels["fb1"]["data"]
    assert bytes(sent) == package.video.read_bytes()
    assert uploads(net) == 1


@BOTH
def test_a_killed_process_leaves_a_lease_then_resumes(module, package, net, client, monkeypatch):
    class Killed(BaseException):
        pass

    def die(*args, **kwargs):
        raise Killed

    monkeypatch.setattr(client, "put" if module is youtube else "post", die if module is youtube else kill_on_upload(client.post, Killed))
    with pytest.raises(Killed):
        module.publish(package, client)
    monkeypatch.undo()
    for name, value in {"KATHA_YOUTUBE_API": net.url, "KATHA_GOOGLE_TOKEN": f"{net.url}/token", "KATHA_FACEBOOK_API": net.url,
                        "KATHA_FACEBOOK_UPLOAD": net.url, "YOUTUBE_CLIENT_ID": "i", "YOUTUBE_CLIENT_SECRET": "s",
                        "YOUTUBE_REFRESH_TOKEN": "r", "FACEBOOK_PAGE_ID": "77", "FACEBOOK_PAGE_TOKEN": "SECRET-TOKEN"}.items():  # fmt: skip
        monkeypatch.setenv(name, value)
    monkeypatch.setattr(paths, "STATE_DB", package.video.parent / "state" / "katha.db")
    with pytest.raises(Held, match="is running"):
        module.publish(package, client)
    let_the_lease_run_out()
    module.publish(package, client)
    assert uploads(net) == 1


def kill_on_upload(real, error):
    def post(url, **kwargs):
        if "video-upload" in url:
            raise error
        return real(url, **kwargs)

    return post


def test_youtube_finishing_without_telling_us_is_recognised(package, net, client):
    net.lose_reply = True
    with pytest.raises(Held):
        youtube.publish(package, client)
    assert youtube.publish(package, client) == "yt1"
    assert len(net.videos) == 1


def test_a_lost_session_is_found_on_the_channel_by_its_marker(package, net, client):
    net.lose_reply = True
    with pytest.raises(Held):
        youtube.publish(package, client)
    net.sessions.clear()
    assert youtube.publish(package, client) == "yt1"
    assert len(net.videos) == 1


@BOTH
def test_an_expired_login_returns_the_episode_to_draft_with_a_reason(module, package, net, client):
    net.expired = True
    with pytest.raises(Held):
        module.publish(package, client)
    row = state.episode("ep001")
    assert row["status"] == "draft"
    assert row["reason"].startswith(module.NAME)
    assert f"katha login {module.NAME}" in row["reason"]
    assert uploads(net) == 0


@BOTH
def test_after_signing_in_again_the_same_film_can_be_retried(module, package, net, client):
    net.expired = True
    with pytest.raises(Held):
        module.publish(package, client)
    net.expired = False
    assert autopilot.retry("ep001") == [module.NAME]
    base.allow_live("ep001", package.sha256, True)  # the earlier approval still counts
    module.publish(package, client)
    assert record(module.NAME)["status"] == "published"
    assert uploads(net) == 1


@pytest.mark.parametrize("why", ["nothing failed", "failed its checks", "changed file"])
def test_only_an_unchanged_film_that_failed_to_upload_can_be_retried(why, package, net, client):
    if why != "nothing failed":
        net.expired = True
        with pytest.raises(Held):
            youtube.publish(package, client)
    if why == "failed its checks":
        state.set_episode("ep001", "draft", "failed checks: loudness")
    if why == "changed file":
        package.video.write_bytes(b"different")
    with pytest.raises(Held):
        autopilot.retry("ep001")
    assert state.episode("ep001")["status"] == ("approved" if why == "nothing failed" else "draft")


def test_the_facebook_token_never_reaches_the_log(package, net, client):
    facebook_id = "fb1"
    net.reels[facebook_id] = {"data": bytearray(), "size": -1, "state": None, "form": None}
    base.claim(package, "facebook")
    base.note(package, "facebook", "uploading", hold=False, remote_id=facebook_id)
    net.down = True
    with pytest.raises(Held) as stopped:
        facebook.publish(package, client)
    everything = str(stopped.value) + record("facebook")["reason"] + "".join(r["message"] for r in state.rows("SELECT message FROM events"))
    assert "SECRET-TOKEN" not in everything
    assert "[token]" in everything


@BOTH
def test_after_three_bad_connections_it_stops_and_asks_for_a_person(module, package, net, client):
    net.down = True
    for _ in range(3):
        assert state.episode("ep001")["status"] == "approved"
        with pytest.raises(Held):
            module.publish(package, client)
    assert record(module.NAME)["status"] == "failed"
    assert state.episode("ep001")["status"] == "draft"


def test_a_worker_pass_stops_at_the_first_platform_that_needs_a_person(package, net, monkeypatch, tmp_path):
    monkeypatch.setattr(paths, "episode_dir", lambda name: episode_dir_real)
    monkeypatch.setattr(paths, "CONFIG", tmp_path / "config")
    (tmp_path / "config" / "publish.yaml").write_text("platforms: {youtube: live, facebook: live}\nunattended: false\n")
    said = []
    net.expired = True
    assert autopilot.work(said.append) == 1
    assert len(said) == 1 and "katha login youtube" in said[0]
    net.expired = False
    autopilot.retry("ep001")
    for _ in range(2):  # the second pass must find nothing left to do
        assert autopilot.work(said.append) == 0
        assert uploads(net) == 2


def test_ten_clean_approvals_earn_unattended_mode_and_one_edit_loses_it(tmp_path, monkeypatch):
    monkeypatch.setattr(paths, "ROOT", tmp_path)
    (tmp_path / "f.mp4").write_bytes(b"x")
    for n in range(10):
        state.set_episode(f"e{n}", "review", file="f.mp4")
        autopilot.approve(f"e{n}", edits=0)
        with state.write() as db:
            db.execute("UPDATE episodes SET approved=? WHERE id=?", (f"2027-01-{n + 1:02d}", f"e{n}"))
    assert autopilot.streak() == autopilot.STREAK
    state.set_episode("e99", "review", file="f.mp4")
    autopilot.approve("e99", edits=2)
    with state.write() as db:
        db.execute("UPDATE episodes SET approved='2027-02-01' WHERE id='e99'")
    assert autopilot.streak() == 0


def test_only_a_checked_episode_can_be_approved():
    state.set_episode("ep001", "draft", "failed checks: loudness")
    with pytest.raises(Held, match="Only an episode that passed"):
        autopilot.approve("ep001", edits=0)
