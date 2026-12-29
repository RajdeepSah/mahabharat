import os
import stat
import threading
from urllib.parse import parse_qs, urlparse

import httpx
import pytest
from fake_platforms import Platforms

from katha import login, paths


@pytest.fixture
def net(monkeypatch):
    fake = Platforms()
    for name, value in {"KATHA_GOOGLE_TOKEN": f"{fake.url}/token", "KATHA_FACEBOOK_API": fake.url, "YOUTUBE_CLIENT_ID": "i",
                        "YOUTUBE_CLIENT_SECRET": "s", "FACEBOOK_APP_ID": "a", "FACEBOOK_APP_SECRET": "app-secret"}.items():  # fmt: skip
        monkeypatch.setenv(name, value)
    for name in ("YOUTUBE_REFRESH_TOKEN", "FACEBOOK_PAGE_ID", "FACEBOOK_PAGE_TOKEN"):
        monkeypatch.setenv(name, "")
        monkeypatch.delenv(name)
    fake.scope = login.SCOPES
    yield fake
    fake.close()


@pytest.fixture
def client():
    with httpx.Client(timeout=5) as c:
        yield c


def person(net, code="good", forge=False):
    """Stands in for the browser and the person pressing Allow."""

    def visit(address):
        asked = {k: v[0] for k, v in parse_qs(urlparse(address).query).items()}
        net.challenge = asked["code_challenge"]

        def press():
            if forge:
                assert httpx.get(asked["redirect_uri"], params={"code": "evil", "state": "guess"}).status_code == 400
            httpx.get(asked["redirect_uri"], params={"code": code, "state": asked["state"]})

        threading.Thread(target=press, daemon=True).start()

    return visit


def quiet(*_):
    pass


def test_youtube_sign_in_saves_the_key_and_keeps_the_rest_of_the_file(net, client):
    paths.ENV_FILE.write_text("# mine\nELEVENLABS_API_KEY=abc\nYOUTUBE_REFRESH_TOKEN=\n")
    login.youtube(client, person(net), wait=5, say=quiet)
    assert paths.ENV_FILE.read_text() == "# mine\nELEVENLABS_API_KEY=abc\nYOUTUBE_REFRESH_TOKEN=NEW-REFRESH\n"
    assert stat.S_IMODE(os.stat(paths.ENV_FILE).st_mode) == 0o600


def test_a_forged_browser_reply_is_ignored(net, client):
    login.youtube(client, person(net, forge=True), wait=5, say=quiet)
    assert "NEW-REFRESH" in paths.ENV_FILE.read_text()


@pytest.mark.parametrize(("setup", "complaint"), [
    ({"code": "bad"}, "Malformed auth code"), ({"scope": "https://www.googleapis.com/auth/youtube.upload"}, "Tick every box"),
    ({"nobody": True}, "timed out"),
], ids=["wrong code", "a permission left unticked", "nobody signs in"])  # fmt: skip
def test_a_failed_sign_in_saves_nothing(net, client, setup, complaint):
    net.scope = setup.get("scope", net.scope)
    browser = quiet if "nobody" in setup else person(net, setup.get("code", "good"))
    with pytest.raises(RuntimeError, match=complaint):
        login.youtube(client, browser, wait=0.3 if "nobody" in setup else 5, say=quiet)
    assert not paths.ENV_FILE.exists()


def test_facebook_saves_the_page_token_not_the_user_token(net, client):
    assert login.facebook_page(client, "short") == "Katha"
    saved = paths.ENV_FILE.read_text()
    assert "FACEBOOK_PAGE_ID=77" in saved and "FACEBOOK_PAGE_TOKEN=PAGE-TOKEN" in saved and "LONG-USER" not in saved


def test_two_pages_means_you_choose(net, client, monkeypatch):
    net.pages.append({"id": "88", "name": "Club", "access_token": "CLUB", "tasks": ["CREATE_CONTENT"]})
    with pytest.raises(RuntimeError, match=r"Katha \(77\), Club \(88\)"):
        login.facebook_page(client, "short")
    monkeypatch.setenv("FACEBOOK_PAGE_ID", "88")
    assert login.facebook_page(client, "short") == "Club"


def test_errors_never_show_a_secret(net, client):
    with pytest.raises(RuntimeError) as refused:
        login.facebook_page(client, "stolen-token")
    assert "Error validating access token" in str(refused.value)
    assert not any(secret in str(refused.value) for secret in ("stolen-token", "app-secret"))


def test_an_account_without_posting_rights_is_refused(net, client):
    net.pages[0]["tasks"] = ["ANALYZE"]
    with pytest.raises(RuntimeError, match="may not post"):
        login.facebook_page(client, "short")
