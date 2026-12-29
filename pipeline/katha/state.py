"""One small SQLite file that remembers what was made, spent and published."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import UTC, date, datetime, timedelta

from . import paths

SCHEMA = """
CREATE TABLE IF NOT EXISTS episodes(
  id TEXT PRIMARY KEY, status TEXT NOT NULL DEFAULT 'draft', reason TEXT NOT NULL DEFAULT '',
  file TEXT NOT NULL DEFAULT '', sha256 TEXT NOT NULL DEFAULT '', edits INTEGER, approved TEXT, updated TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS spend(
  id INTEGER PRIMARY KEY, episode TEXT NOT NULL, shot TEXT NOT NULL, provider TEXT NOT NULL, item TEXT NOT NULL,
  unit TEXT NOT NULL, amount TEXT NOT NULL, status TEXT NOT NULL, ref TEXT NOT NULL DEFAULT '', created TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS publications(
  episode TEXT NOT NULL, platform TEXT NOT NULL, status TEXT NOT NULL, session TEXT NOT NULL DEFAULT '',
  remote_id TEXT NOT NULL DEFAULT '', sha256 TEXT NOT NULL DEFAULT '', reason TEXT NOT NULL DEFAULT '',
  attempts INTEGER NOT NULL DEFAULT 0, busy_until TEXT NOT NULL DEFAULT '',
  updated TEXT NOT NULL, PRIMARY KEY(episode, platform));
CREATE TABLE IF NOT EXISTS events(
  id INTEGER PRIMARY KEY, at TEXT NOT NULL, episode TEXT NOT NULL, level TEXT NOT NULL, message TEXT NOT NULL);
"""


def now(day: date | None = None, ahead: int = 0) -> str:
    """The time as text, optionally some minutes ahead. ISO text in UTC sorts in time order."""
    stamp = datetime.now(UTC) + timedelta(minutes=ahead)
    if day:
        stamp = stamp.replace(year=day.year, month=day.month, day=day.day)
    return stamp.isoformat(timespec="seconds")


def connect() -> sqlite3.Connection:
    paths.STATE_DB.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(paths.STATE_DB, timeout=20, isolation_level=None)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA journal_mode=WAL")
    db.executescript(SCHEMA)
    return db


@contextmanager
def write():
    """A transaction that takes the lock first, so two workers can never both pass the same check."""
    db = connect()
    try:
        db.execute("BEGIN IMMEDIATE")
        yield db
        db.execute("COMMIT")
    except BaseException:
        if db.in_transaction:
            db.execute("ROLLBACK")
        raise
    finally:
        db.close()


def rows(sql: str, args: tuple = ()) -> list[sqlite3.Row]:
    db = connect()
    try:
        return db.execute(sql, args).fetchall()
    finally:
        db.close()


def log(episode: str, message: str, level: str = "info") -> None:
    with write() as db:
        db.execute("INSERT INTO events(at, episode, level, message) VALUES(?,?,?,?)", (now(), episode, level, message))


def episode(name: str) -> sqlite3.Row:
    with write() as db:
        db.execute("INSERT OR IGNORE INTO episodes(id, updated) VALUES(?,?)", (name, now()))
    return rows("SELECT * FROM episodes WHERE id=?", (name,))[0]


def set_episode(name: str, status: str, reason: str = "", **extra: str | int) -> None:
    episode(name)
    fields = {"status": status, "reason": reason, "updated": now(), **extra}
    assignments = ", ".join(f"{k}=?" for k in fields)
    with write() as db:
        db.execute(f"UPDATE episodes SET {assignments} WHERE id=?", (*fields.values(), name))
    log(name, f"{status}{': ' + reason if reason else ''}", "error" if reason else "info")
