"""Facebook Page Reels through the Graph API."""

from __future__ import annotations

import os
from datetime import datetime

import httpx

from .base import Held, Package, claim, finish, note, stumble

NAME = "facebook"
VERSION = "v27.0"


def host() -> str:
    return os.environ.get("KATHA_FACEBOOK_API", "https://graph.facebook.com")


def upload_host() -> str:
    return os.environ.get("KATHA_FACEBOOK_UPLOAD", "https://rupload.facebook.com")


def request(package: Package, publish_at: datetime | None = None) -> dict:
    """The final call. Without a time the Reel stays a draft until a person presses publish."""
    body = {
        "upload_phase": "finish",
        "video_state": "SCHEDULED" if publish_at else "DRAFT",
        "title": package.title[:255],
        "description": f"{package.description}\n\n{package.marker}",
        "is_ai_generated": "true",
    }
    if publish_at:
        body["scheduled_publish_time"] = str(int(publish_at.timestamp()))
    return body


def account() -> tuple[str, str]:
    page, key = os.environ.get("FACEBOOK_PAGE_ID"), os.environ.get("FACEBOOK_PAGE_TOKEN")
    if not page or not key:
        raise Held("Missing in .env: FACEBOOK_PAGE_ID and FACEBOOK_PAGE_TOKEN")
    return page, key


def checked(reply: httpx.Response) -> httpx.Response:
    """Let good answers through. Code 190 is Meta's way of saying the sign-in has ended, so say what to do about it."""
    if reply.is_client_error and '"code":190' in reply.text.replace(" ", ""):
        raise Held("The Facebook Page token is no longer valid. Run `katha login facebook`")
    return reply.raise_for_status()


def look_up(client: httpx.Client, video_id: str, key: str) -> dict:
    reply = checked(client.get(f"{host()}/{VERSION}/{video_id}", params={"fields": "status", "access_token": key}))
    return reply.json().get("status", {})


def publish(package: Package, client: httpx.Client, publish_at: datetime | None = None) -> str:
    """Start, send, finish. After a crash, ask Facebook what it already has before doing anything."""
    row = claim(package, NAME)
    if row["status"] == "published":
        return row["remote_id"]
    try:
        page, key = account()
        video_id, sent, size = row["remote_id"], 0, package.video.stat().st_size
        if video_id:
            status = look_up(client, video_id, key)
            if status.get("publishing_phase", {}).get("status") == "complete":
                return finish(package, NAME, video_id)
            phase = status.get("uploading_phase", {})
            # Meta's field really is spelled "bytes_transfered".
            sent = size if phase.get("status") == "complete" else int(phase.get("bytes_transfered", 0))
        else:
            start = checked(client.post(f"{host()}/{VERSION}/{page}/video_reels", data={"upload_phase": "start", "access_token": key}))
            video_id = start.json()["video_id"]
            note(package, NAME, "uploading", remote_id=video_id)  # saved before the first byte goes out
        if sent < size:
            with package.video.open("rb") as f:
                f.seek(sent)
                reply = client.post(
                    f"{upload_host()}/video-upload/{VERSION}/{video_id}", content=f.read(),
                    headers={"Authorization": f"OAuth {key}", "offset": str(sent), "file_size": str(size)},
                )  # fmt: skip
            checked(reply)
        checked(client.post(f"{host()}/{VERSION}/{page}/video_reels",
                            data={**request(package, publish_at), "video_id": video_id, "access_token": key}))  # fmt: skip
        return finish(package, NAME, video_id)
    except (httpx.HTTPError, Held, KeyError) as problem:
        raise stumble(package, NAME, problem, secret=os.environ.get("FACEBOOK_PAGE_TOKEN", "")) from problem
