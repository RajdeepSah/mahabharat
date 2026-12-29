"""The money guard. Nothing that costs anything may run without passing through reserve()."""

from __future__ import annotations

from contextlib import contextmanager
from datetime import date
from decimal import Decimal

import yaml

from . import state
from .paths import CONFIG, PAUSE


class Refused(RuntimeError):
    """The job was not started and nothing was spent."""


def _read(name: str) -> dict:
    return yaml.safe_load((CONFIG / name).read_text(encoding="utf-8"))


def price(item: str, quantity: float, today: date | None = None) -> tuple[str, Decimal]:
    """Provider and cost for a job. A missing or out-of-date price is a refusal, never a guess."""
    today = today or date.today()
    entry = _read("prices.yaml")["items"].get(item)
    if entry is None:
        raise Refused(f"No price on file for '{item}'. Add it to config/prices.yaml before using it.")
    if today > entry["valid_until"]:
        raise Refused(f"The price for '{item}' was quoted on {entry['quoted']} and expired {entry['valid_until']}. Get a new quote.")
    return entry["provider"], Decimal(str(entry["price"])) * Decimal(str(quantity)) / Decimal(str(entry.get("per", 1)))


def reserve(episode: str, shot: str, item: str, quantity: float, today: date | None = None) -> int:
    """Set the cost aside before the job starts. Raises Refused if any limit would be passed."""
    if PAUSE.exists():
        raise Refused("A PAUSE file is present. Delete it to allow spending again.")
    provider, cost = price(item, quantity, today)
    limits = _read("limits.yaml")
    if provider not in limits["providers"]:
        raise Refused(f"No spending limit is set for '{provider}' in config/limits.yaml.")
    with state.write() as db:
        tries = db.execute(
            "SELECT COUNT(*) FROM spend WHERE episode=? AND shot=? AND item=? AND status!='refunded'", (episode, shot, item)
        ).fetchone()[0]
        if tries >= limits["max_attempts_per_shot"]:
            raise Refused(f"{shot} has already used its {tries} attempts at {item}.")
        cap = limits["providers"][provider]
        month = (today or date.today()).strftime("%Y-%m")
        for label, where, args, limit in (
            ("this episode", "episode=?", (episode,), cap["episode"]),
            ("this month", "substr(created,1,7)=?", (month,), cap["month"]),
        ):
            used = sum(Decimal(r[0]) for r in db.execute(
                f"SELECT amount FROM spend WHERE provider=? AND status!='refunded' AND {where}", (provider, *args)))  # fmt: skip
            if used + cost > Decimal(str(limit)):
                raise Refused(f"{cost} {cap['unit']} for {shot} would pass the {provider} limit for {label} ({used} of {limit} used).")
        return db.execute(
            "INSERT INTO spend(episode, shot, provider, item, unit, amount, status, created) VALUES(?,?,?,?,?,?,'reserved',?)",
            (episode, shot, provider, item, cap["unit"], str(cost), state.now(today)),
        ).lastrowid


def settle(entry: int, ref: str = "", actual: float | None = None) -> None:
    with state.write() as db:
        if actual is not None:
            db.execute("UPDATE spend SET amount=? WHERE id=?", (str(actual), entry))
        db.execute("UPDATE spend SET status='spent', ref=? WHERE id=?", (ref, entry))


def refund(entry: int, why: str) -> None:
    with state.write() as db:
        db.execute("UPDATE spend SET status='refunded', ref=? WHERE id=?", (why, entry))


@contextmanager
def paid(episode: str, shot: str, item: str, quantity: float):
    """Reserve, run, then settle.

    A failure keeps the reservation. We may have been charged, and assuming otherwise is how a retry loop
    empties an account; `katha spend refund` releases it once the provider confirms.
    """
    entry = reserve(episode, shot, item, quantity)
    yield entry
    settle(entry)
