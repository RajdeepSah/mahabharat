"""What both platforms share: the live switch, the one-record rule, and what happens when an upload dies."""

from __future__ import annotations

import hashlib
import os
from dataclasses import dataclass
from pathlib import Path

import httpx

from .. import paths, state

LIVE_WORDS = "yes, publish"
LEASE_MINUTES = 15
MAX_TRIES = 3


class Held(RuntimeError):
    """The upload was not attempted, or stopped safely. The episode goes back to draft."""


@dataclass(frozen=True)
class Package:
    """Everything an uploader needs, already checked."""

    episode: str
    title: str
    description: str
    tags: list[str]
    video: Path
    sha256: str
    thumbnail: Path | None = None

    @property
    def marker(self) -> str:
        """Hidden in plain sight in the description, so a lost upload can be found again on the channel."""
        return f"katha:{self.episode}:{self.sha256[:10]}"


def digest(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def allow_live(episode: str, sha256: str, live_flag: bool) -> None:
    """Three separate yeses are needed. Any one missing means nothing leaves this machine."""
    if paths.PAUSE.exists():
        raise Held("A PAUSE file is present")
    if not live_flag:
        raise Held("This is a dry run. Add --live to upload")
    if os.environ.get("KATHA_ALLOW_LIVE") != LIVE_WORDS:
        raise Held(f'KATHA_ALLOW_LIVE is not set to "{LIVE_WORDS}" in .env')
    row = state.episode(episode)
    if row["status"] not in ("approved", "publishing", "published"):
        raise Held(f"{episode} has not been approved (it is '{row['status']}')")
    if row["sha256"] != sha256:
        raise Held(f"{episode} changed after it was approved. Approve the new file first")


def claim(package: Package, platform: str) -> dict:
    """Take the single record for this episode and platform, and hold it while we work.

    The primary key makes a second record impossible. The lease stops two workers sharing the first one;
    if this process dies, the lease runs out and the next run picks the upload up where it stopped.
    """
    with state.write() as db:
        db.execute(
            "INSERT OR IGNORE INTO publications(episode, platform, status, sha256, updated) VALUES(?,?,'claimed',?,?)",
            (package.episode, platform, package.sha256, state.now()),
        )
        row = dict(db.execute(
            "SELECT * FROM publications WHERE episode=? AND platform=?", (package.episode, platform)).fetchone())  # fmt: skip
        if row["status"] == "published":
            return row
        if row["busy_until"] > state.now():
            raise Held(f"Another upload of {package.episode} to {platform} is running (held until {row['busy_until']})")
        if row["sha256"] != package.sha256 and (row["session"] or row["remote_id"]):
            raise Held(f"An earlier upload of a different {package.episode} file is unfinished on {platform}. Check it by hand")
        db.execute("UPDATE publications SET busy_until=? WHERE episode=? AND platform=?",
                   (state.now(ahead=LEASE_MINUTES), package.episode, platform))  # fmt: skip
    return row


def note(package: Package, platform: str, status: str, hold: bool = True, **fields: str | int) -> None:
    """Write down what we know before the next risky step, never after it."""
    lease = state.now(ahead=LEASE_MINUTES) if hold else ""
    values = {"status": status, "sha256": package.sha256, "busy_until": lease, "updated": state.now(), **fields}
    assignments = ", ".join(f"{k}=?" for k in values)
    with state.write() as db:
        db.execute(f"UPDATE publications SET {assignments} WHERE episode=? AND platform=?",
                   (*values.values(), package.episode, platform))  # fmt: skip


def finish(package: Package, platform: str, remote_id: str) -> str:
    note(package, platform, "published", hold=False, remote_id=remote_id, reason="")
    state.log(package.episode, f"{platform}: published as {remote_id}")
    return remote_id


def temporary(problem: Exception) -> bool:
    """No internet, a timeout or a server-side fault. Worth another try later; anything else needs a person."""
    if isinstance(problem, httpx.HTTPStatusError):
        return problem.response.status_code >= 500 or problem.response.status_code == 429
    return isinstance(problem, httpx.TransportError)


def stumble(package: Package, platform: str, problem: Exception, secret: str = "") -> Held:
    """Record a failure. Temporary ones may run again, up to MAX_TRIES; the rest go straight back to draft."""
    reason = str(problem) if isinstance(problem, Held) else f"{type(problem).__name__}: {problem}"
    if secret:  # request addresses can carry the token, and errors quote the address
        reason = reason.replace(secret, "[token]")
    reason = reason[:500]
    row = state.rows("SELECT attempts FROM publications WHERE episode=? AND platform=?", (package.episode, platform))
    tries = (row[0]["attempts"] if row else 0) + 1
    if temporary(problem) and tries < MAX_TRIES:
        note(package, platform, "waiting", hold=False, reason=reason, attempts=tries)
        state.log(package.episode, f"{platform}: try {tries} of {MAX_TRIES} failed, will retry. {reason}", "warning")
        return Held(f"Try {tries} of {MAX_TRIES} failed, and the next run will try again. {reason}")
    note(package, platform, "failed", hold=False, reason=reason, attempts=tries)
    state.set_episode(package.episode, "draft", f"{platform}: {reason}")
    return Held(f"Back to draft. {reason}")
