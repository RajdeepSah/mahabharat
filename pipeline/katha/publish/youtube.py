"""YouTube Data API v3, resumable upload."""

from __future__ import annotations

import os
import re
from datetime import datetime

import httpx

from .base import Held, Package, claim, finish, note, stumble

NAME = "youtube"
CHUNK = 8 * 1024 * 1024  # must be a multiple of 256 KiB
PARTS = "snippet,status,paidProductPlacementDetails"


def host() -> str:
    return os.environ.get("KATHA_YOUTUBE_API", "https://www.googleapis.com")


def request(package: Package, publish_at: datetime | None = None) -> dict:
    """The exact body we send. Privacy is always stated: YouTube treats a missing value as public."""
    status = {
        "privacyStatus": "private",
        "selfDeclaredMadeForKids": False,
        "containsSyntheticMedia": True,
        "embeddable": True,
        "license": "youtube",
    }
    if publish_at:
        status["publishAt"] = publish_at.astimezone().isoformat(timespec="seconds")
    return {
        "snippet": {
            "title": package.title[:100],
            "description": f"{package.description}\n\n{package.marker}"[:4900],
            "tags": package.tags,
            "categoryId": "24",  # Entertainment
            "defaultLanguage": "en",
            "defaultAudioLanguage": "en",
        },
        "status": status,
        "paidProductPlacementDetails": {"hasPaidProductPlacement": False},
    }


def token(client: httpx.Client) -> str:
    """Swap the saved refresh token for a one-hour access token."""
    names = ("YOUTUBE_CLIENT_ID", "YOUTUBE_CLIENT_SECRET", "YOUTUBE_REFRESH_TOKEN")
    if missing := [n for n in names if not os.environ.get(n)]:
        raise Held(f"Missing in .env: {', '.join(missing)}")
    reply = client.post(
        os.environ.get("KATHA_GOOGLE_TOKEN", "https://oauth2.googleapis.com/token"),
        data={"client_id": os.environ[names[0]], "client_secret": os.environ[names[1]],
              "refresh_token": os.environ[names[2]], "grant_type": "refresh_token"},
    )  # fmt: skip
    if reply.status_code == 400 and "invalid_grant" in reply.text:
        raise Held("YouTube login expired. Run `katha login youtube`. If it expires every week, the Google app is in "
                   "Testing mode: docs/09-setup-checklist.md shows how to change that")  # fmt: skip
    reply.raise_for_status()
    return reply.json()["access_token"]


def received(client: httpx.Client, session: str, size: int) -> tuple[int, dict | None]:
    """Ask the server how much of the file it already holds. Returns (bytes, finished video or None)."""
    reply = client.put(session, headers={"Content-Range": f"bytes */{size}"})
    if reply.status_code in (200, 201):
        return size, reply.json()
    if reply.status_code == 308:
        held = re.match(r"bytes=0-(\d+)", reply.headers.get("range", ""))
        return (int(held.group(1)) + 1 if held else 0), None
    if reply.status_code in (404, 410):
        return -1, None  # the session is gone
    reply.raise_for_status()
    raise Held(f"Unexpected answer {reply.status_code} while checking an upload")


def find_on_channel(client: httpx.Client, auth: dict, marker: str) -> str | None:
    """Look through our own recent uploads for the marker, in case one finished without us hearing back."""
    me = client.get(f"{host()}/youtube/v3/channels", params={"part": "contentDetails", "mine": "true"}, headers=auth)
    me.raise_for_status()
    uploads = me.json()["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    page = client.get(f"{host()}/youtube/v3/playlistItems", headers=auth,
                      params={"part": "snippet", "playlistId": uploads, "maxResults": 50})  # fmt: skip
    page.raise_for_status()
    for item in page.json().get("items", []):
        if marker in item["snippet"].get("description", ""):
            return item["snippet"]["resourceId"]["videoId"]
    return None


def publish(package: Package, client: httpx.Client, publish_at: datetime | None = None) -> str:
    """Upload once. Safe to call again after any crash: it resumes or recognises the earlier upload."""
    row = claim(package, NAME)
    if row["status"] == "published":
        return row["remote_id"]
    try:
        auth = {"Authorization": f"Bearer {token(client)}"}
        size, session, sent = package.video.stat().st_size, row["session"], 0
        if session:
            sent, done = received(client, session, size)
            if done:
                return finish(package, NAME, done["id"])
        if not session or sent < 0:
            # No live session, but an earlier attempt may still have landed. Look before uploading.
            if row["session"] and (found := find_on_channel(client, auth, package.marker)):
                return finish(package, NAME, found)
            start = client.post(
                f"{host()}/upload/youtube/v3/videos", params={"uploadType": "resumable", "part": PARTS},
                headers={**auth, "X-Upload-Content-Length": str(size), "X-Upload-Content-Type": "video/mp4"},
                json=request(package, publish_at),
            )  # fmt: skip
            start.raise_for_status()
            session, sent = start.headers["location"], 0
            note(package, NAME, "uploading", session=session)  # saved before the first byte goes out
        with package.video.open("rb") as f:
            while True:
                f.seek(sent)
                block = f.read(CHUNK)
                reply = client.put(session, content=block, headers={
                    **auth, "Content-Range": f"bytes {sent}-{sent + len(block) - 1}/{size}", "Content-Type": "video/mp4"})  # fmt: skip
                if reply.status_code in (200, 201):
                    return finish(package, NAME, reply.json()["id"])
                if reply.status_code != 308:
                    reply.raise_for_status()
                held = re.match(r"bytes=0-(\d+)", reply.headers.get("range", ""))
                sent = int(held.group(1)) + 1 if held else 0
    except (httpx.HTTPError, Held, KeyError, IndexError) as problem:
        raise stumble(package, NAME, problem) from problem
