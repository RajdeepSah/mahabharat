import shutil

import pytest

from katha import budget, paths, state


@pytest.fixture(autouse=True)
def own_world(tmp_path, monkeypatch):
    """Every test gets its own database, limits and PAUSE file, and can never reach the real services."""
    monkeypatch.setattr(paths, "STATE_DB", tmp_path / "state" / "katha.db")
    monkeypatch.setattr(paths, "PAUSE", tmp_path / "PAUSE")
    monkeypatch.setattr(budget, "PAUSE", tmp_path / "PAUSE")
    monkeypatch.setattr(paths, "ENV_FILE", tmp_path / ".env")
    shutil.copytree(paths.CONFIG, tmp_path / "config")
    monkeypatch.setattr(budget, "CONFIG", tmp_path / "config")
    for name in ("KATHA_ALLOW_LIVE", "ELEVENLABS_API_KEY", "YOUTUBE_REFRESH_TOKEN", "FACEBOOK_PAGE_TOKEN"):
        monkeypatch.delenv(name, raising=False)
    for name in ("KATHA_YOUTUBE_API", "KATHA_GOOGLE_TOKEN", "KATHA_FACEBOOK_API", "KATHA_FACEBOOK_UPLOAD", "KATHA_ELEVENLABS_API"):
        monkeypatch.setenv(name, "http://127.0.0.1:9")  # nothing listens here
    return state
