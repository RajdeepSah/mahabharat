"""When the pipeline may publish without a person, and one pass of the unattended worker."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import httpx
import yaml

from . import paths, state
from .models import load_script
from .publish import describe, facebook, youtube
from .publish.base import Held, allow_live, claim, digest, note

PLATFORMS = {"youtube": youtube, "facebook": facebook}
STREAK = 10  # approvals in a row, none of them edited, before the worker may approve by itself
WAIT_HOURS = 24  # even then, every episode sits private this long first


def streak() -> int:
    """How many of the latest approved episodes needed no edits, counting back from the newest."""
    count = 0
    for row in state.rows("SELECT edits FROM episodes WHERE approved IS NOT NULL ORDER BY approved DESC"):
        if row["edits"] != 0:
            break
        count += 1
    return count


def publish(episode: str, platform: str, live: bool, publish_at: datetime | None = None,
            client: httpx.Client | None = None) -> tuple[str, dict]:  # fmt: skip
    """One episode to one platform. A dry run builds the same request, records it, and sends nothing."""
    row, module = state.episode(episode), PLATFORMS[platform]
    if not row["file"]:
        raise Held(f"{episode} has no finished video yet")
    script = load_script(paths.episode_dir(episode))
    package = describe.package(script, paths.ROOT / row["file"])
    body = module.request(package, publish_at)
    if not live:
        if claim(package, platform)["status"] not in ("published", "uploading", "waiting"):
            note(package, platform, "dry-run", hold=False)
        return "dry-run", body
    allow_live(episode, package.sha256, live)
    return module.publish(package, client or httpx.Client(timeout=300), publish_at), body


def work(say=print) -> int:
    """One pass: publish what a person approved, and approve alone only once the streak is earned."""
    if paths.PAUSE.exists():
        say("PAUSE file found; nothing done")
        return 0
    settings = yaml.safe_load((paths.CONFIG / "publish.yaml").read_text(encoding="utf-8"))
    later = datetime.now(UTC) + timedelta(hours=WAIT_HOURS)
    if settings["unattended"] and streak() >= STREAK:
        for row in state.rows("SELECT id FROM episodes WHERE status='review' ORDER BY id"):
            approve(row["id"], edits=0, by="autopilot")
            say(f"{row['id']}: approved by the {STREAK}-episode rule; goes public after {WAIT_HOURS} hours")
    problems = 0
    for row in state.rows("SELECT id FROM episodes WHERE status='approved' ORDER BY id"):
        for platform, mode in settings["platforms"].items():
            if mode == "off":
                continue
            if state.episode(row["id"])["status"] != "approved":
                break  # the platform before this one sent it back to draft, so it waits for a person
            try:
                result, _ = publish(row["id"], platform, live=mode == "live", publish_at=later if settings["unattended"] else None)
                say(f"{row['id']} -> {platform}: {result}")
            except Held as reason:
                problems += 1
                say(f"{row['id']} -> {platform}: held. {reason}")
    return problems


def retry(episode: str) -> list[str]:
    """Put an episode back in line once a person has fixed what stopped its upload, such as an expired login.

    The approval still counts because the film is the same file. Uploads carry on from where they stopped.
    """
    row = state.episode(episode)
    failed = [r["platform"] for r in state.rows("SELECT platform FROM publications WHERE episode=? AND status='failed'", (episode,))]
    if row["status"] != "draft" or not failed or not row["reason"].startswith(tuple(failed)):
        raise Held(f"{episode} is '{row['status']}' and is not waiting on a failed upload")
    if digest(paths.ROOT / row["file"]) != row["sha256"]:
        raise Held(f"{episode} changed after it was approved. Render and approve it again")
    with state.write() as db:
        db.execute("UPDATE publications SET status='waiting', attempts=0, busy_until='', updated=? WHERE episode=? AND status='failed'",
                   (state.now(), episode))  # fmt: skip
    state.set_episode(episode, "approved")
    return failed


def approve(episode: str, edits: int, by: str = "you") -> str:
    row = state.episode(episode)
    if row["status"] != "review":
        raise Held(f"{episode} is '{row['status']}'. Only an episode that passed every check ('review') can be approved")
    sha = digest(paths.ROOT / row["file"])
    state.set_episode(episode, "approved", sha256=sha, edits=edits, approved=state.now())
    state.log(episode, f"approved by {by} with {edits} edits")
    return sha
