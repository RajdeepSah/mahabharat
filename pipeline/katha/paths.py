"""Where everything lives. Nothing else in the package builds a path from scratch."""

from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(os.environ.get("KATHA_ROOT", Path(__file__).resolve().parents[2]))
CONFIG = ROOT / "config"
LIBRARY = ROOT / "assets" / "library"
FONTS = LIBRARY / "fonts"
MODELS = ROOT / "pipeline" / "models"
STATE_DB = ROOT / "state" / "katha.db"
PAUSE = ROOT / "PAUSE"
ENV_FILE = ROOT / ".env"


def episode_dir(episode: str) -> Path:
    path = ROOT / "episodes" / episode
    if not (path / "script.yaml").exists():
        raise FileNotFoundError(f"No script found at {path / 'script.yaml'}")
    return path


def load_env() -> None:
    """Read KEY=value lines from .env without overriding what the shell already set."""
    if not ENV_FILE.exists():
        return
    for raw in ENV_FILE.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip("'\""))
