"""One-time sign-in for each platform. Keys go straight into .env; nothing secret is ever printed."""

from __future__ import annotations

import base64
import hashlib
import os
import secrets
import time
import webbrowser
from collections.abc import Callable
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlencode, urlparse

import httpx

from . import paths
from .publish import facebook

GOOGLE = "https://accounts.google.com/o/oauth2/v2/auth"
# upload: send videos. readonly: look for our own lost uploads, so a crash never becomes a duplicate.
SCOPES = "https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly"


def save(values: dict[str, str]) -> None:
    """Add or replace lines in .env, keep every other line, and let only this user read the file."""
    lines = paths.ENV_FILE.read_text(encoding="utf-8").splitlines() if paths.ENV_FILE.exists() else []
    for key, value in values.items():
        fresh = f"{key}={value}"
        places = [i for i, line in enumerate(lines) if line.split("=", 1)[0].strip() == key]
        if places:
            lines[places[0]] = fresh
        else:
            lines.append(fresh)
        os.environ[key] = value
    paths.ENV_FILE.touch(mode=0o600)
    paths.ENV_FILE.chmod(0o600)
    paths.ENV_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")


def need(*names: str) -> list[str]:
    if missing := [n for n in names if not os.environ.get(n)]:
        raise RuntimeError(f"Fill in {', '.join(missing)} in .env first. docs/09-setup-checklist.md says where to find them")
    return [os.environ[n] for n in names]


def answer(reply: httpx.Response) -> dict:
    """The reply as data. Errors are rebuilt from the message alone, because addresses here contain secrets."""
    try:
        body = reply.json()
    except ValueError:
        body = {}
    if reply.is_success and body:
        return body
    problem = body.get("error_description") or body.get("error") or "no reason given"
    raise RuntimeError(f"Sign-in refused ({reply.status_code}): {problem.get('message') if isinstance(problem, dict) else problem}")


def youtube(client: httpx.Client, browser: Callable[[str], object] = webbrowser.open, wait: float = 300, say=print) -> None:
    """Google's sign-in for desktop apps: approve in the browser, and the answer comes back to this computer."""
    client_id, client_secret = need("YOUTUBE_CLIENT_ID", "YOUTUBE_CLIENT_SECRET")
    verifier, state, heard = secrets.token_urlsafe(64), secrets.token_urlsafe(24), {}

    class Listener(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            asked = {k: v[0] for k, v in parse_qs(urlparse(self.path).query).items()}
            ours = secrets.compare_digest(asked.get("state", ""), state)  # ignore anything that is not our own sign-in
            if ours:
                heard.update(asked)
            self.send_response(200 if ours else 400)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(b"Signed in. You can close this tab." if ours and "code" in asked else b"Not signed in.")

    with HTTPServer(("127.0.0.1", 0), Listener) as server:
        back = f"http://127.0.0.1:{server.server_port}"
        challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
        address = f"{GOOGLE}?" + urlencode({
            "client_id": client_id, "redirect_uri": back, "response_type": "code", "scope": SCOPES, "state": state,
            "code_challenge": challenge, "code_challenge_method": "S256", "access_type": "offline", "prompt": "consent",
        })  # fmt: skip
        say(f"Opening your browser. If nothing happens, open this address yourself:\n{address}\n")
        browser(address)
        deadline = time.monotonic() + wait
        while not heard and (left := deadline - time.monotonic()) > 0:
            server.timeout = left
            server.handle_request()
    if "code" not in heard:
        raise RuntimeError(f"No sign-in arrived ({heard.get('error', 'timed out')}). Nothing was saved")
    got = answer(client.post(os.environ.get("KATHA_GOOGLE_TOKEN", "https://oauth2.googleapis.com/token"), data={
        "client_id": client_id, "client_secret": client_secret, "code": heard["code"], "code_verifier": verifier,
        "grant_type": "authorization_code", "redirect_uri": back}))  # fmt: skip
    if missing := set(SCOPES.split()) - set(got.get("scope", SCOPES).split()):
        raise RuntimeError(f"Tick every box on Google's page. Missing: {', '.join(sorted(missing))}")
    save({"YOUTUBE_REFRESH_TOKEN": got["refresh_token"]})


def facebook_page(client: httpx.Client, short_token: str) -> str:
    """Trade a one-hour user token for a Page token that does not expire. Returns the Page's name."""
    app_id, app_secret = need("FACEBOOK_APP_ID", "FACEBOOK_APP_SECRET")
    graph = f"{facebook.host()}/{facebook.VERSION}"
    long = answer(client.get(f"{graph}/oauth/access_token", params={
        "grant_type": "fb_exchange_token", "client_id": app_id, "client_secret": app_secret,
        "fb_exchange_token": short_token}))["access_token"]  # fmt: skip
    pages = answer(client.get(f"{graph}/me/accounts", params={"fields": "id,name,access_token,tasks", "access_token": long}))["data"]
    wanted = os.environ.get("FACEBOOK_PAGE_ID")
    found = [p for p in pages if p["id"] == wanted] if wanted else pages
    if len(found) != 1:
        listed = ", ".join(f"{p['name']} ({p['id']})" for p in pages) or "none"
        raise RuntimeError(f"Set FACEBOOK_PAGE_ID in .env to one of your Pages. This login can see: {listed}")
    page = found[0]
    if "CREATE_CONTENT" not in page.get("tasks", []):
        raise RuntimeError(f"This account may not post to {page['name']}. Its role on the Page needs content access")
    save({"FACEBOOK_PAGE_ID": page["id"], "FACEBOOK_PAGE_TOKEN": page["access_token"]})
    return page["name"]
