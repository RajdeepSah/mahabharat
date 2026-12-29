"""A pretend YouTube, Facebook and ElevenLabs on this machine. It can drop connections, lose sessions and expire logins."""

import base64
import hashlib
import json
import re
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse


class Platforms:
    def __init__(self):
        self.requests, self.videos, self.sessions = [], {}, {}
        self.reels = {}
        self.speech = []  # every body sent to the voice service
        self.speech_error = None
        self.challenge = self.scope = ""
        self.pages = [{"id": "77", "name": "Katha", "access_token": "PAGE-TOKEN", "tasks": ["CREATE_CONTENT"]}]
        self.drop_after = None  # cut the line once this many bytes have arrived
        self.lose_reply = False  # finish the job, then cut the line before answering
        self.expired = False
        self.down = False
        brain = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *args):
                pass

            def answer(self, code, body=None, **headers):
                data = json.dumps(body or {}).encode()
                self.send_response(code)
                for k, v in headers.items():
                    self.send_header(k, v)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def hang_up(self):
                self.close_connection = True
                self.connection.close()

            def take(self, store):
                """Read the body into `store`, or cut the line partway."""
                left = int(self.headers.get("Content-Length", 0))
                while left:
                    piece = self.rfile.read(min(left, 16_384))
                    if not piece:
                        return False
                    left -= len(piece)
                    store.extend(piece)
                    if brain.drop_after is not None and len(store) >= brain.drop_after:
                        brain.drop_after = None
                        self.hang_up()
                        return False
                return True

            def handle_any(self):
                url = urlparse(self.path)
                brain.requests.append((self.command, url.path))
                if brain.down:
                    self.take(bytearray())
                    return self.answer(503)
                if url.path.startswith("/session/"):
                    return self.session(url.path)
                if url.path.startswith("/video-upload/"):
                    return self.reel_bytes(url.path.rsplit("/", 1)[1])
                body = bytearray()
                self.take(body)
                if url.path == "/token":
                    form = {k: v[0] for k, v in parse_qs(body.decode()).items()}
                    if form["grant_type"] == "authorization_code":
                        proof = base64.urlsafe_b64encode(hashlib.sha256(form["code_verifier"].encode()).digest()).rstrip(b"=").decode()
                        if form["code"] != "good" or proof != brain.challenge:
                            return self.answer(400, {"error": "invalid_grant", "error_description": "Malformed auth code."})
                        return self.answer(200, {"access_token": "t", "refresh_token": "NEW-REFRESH", "scope": brain.scope})
                    return self.answer(400, {"error": "invalid_grant"}) if brain.expired else self.answer(200, {"access_token": "t"})
                if url.path.endswith("/oauth/access_token"):
                    asked = {k: v[0] for k, v in parse_qs(url.query).items()}
                    if asked["fb_exchange_token"] != "short" or asked["client_secret"] != "app-secret":
                        return self.answer(400, {"error": {"code": 190, "message": "Error validating access token"}})
                    return self.answer(200, {"access_token": "LONG-USER", "expires_in": 5183944})
                if url.path.endswith("/me/accounts"):
                    return self.answer(200, {"data": brain.pages})
                if url.path == "/upload/youtube/v3/videos":
                    name = str(len(brain.sessions) + 1)
                    brain.sessions[name] = {"meta": json.loads(body), "data": bytearray(), "id": None,
                                            "size": int(self.headers["X-Upload-Content-Length"])}  # fmt: skip
                    return self.answer(200, Location=f"{brain.url}/session/{name}")
                if url.path == "/youtube/v3/channels":
                    return self.answer(200, {"items": [{"contentDetails": {"relatedPlaylists": {"uploads": "UU"}}}]})
                if url.path == "/youtube/v3/playlistItems":
                    return self.answer(200, {"items": [
                        {"snippet": {"description": m["snippet"]["description"], "resourceId": {"videoId": v}}}
                        for v, m in brain.videos.items()]})  # fmt: skip
                if url.path.startswith("/v1/text-to-speech/"):
                    return self.say(json.loads(body))
                if url.path.endswith("/video_reels"):
                    return self.reel_step({k: v[0] for k, v in parse_qs(body.decode()).items()})
                video = url.path.rsplit("/", 1)[1]
                if brain.expired:
                    return self.answer(400, {"error": {"code": 190, "message": "expired"}})
                reel = brain.reels[video]
                return self.answer(200, {"status": {
                    "uploading_phase": {"status": "complete" if len(reel["data"]) == reel["size"] else "in_progress",
                                        "bytes_transfered": len(reel["data"])},
                    "publishing_phase": {"status": "complete" if reel["state"] == "PUBLISHED" else "not_started"}}})  # fmt: skip

            def say(self, asked):
                """0.4 s of silence, then a tone lasting 0.05 s per character, timed the way the real reply is."""
                brain.speech.append(asked)
                if brain.speech_error:
                    return self.answer(brain.speech_error, {"detail": {"status": "quota_exceeded", "message": "no credits left"}})
                assert set(asked["voice_settings"]) <= {"stability", "similarity_boost"}, "v4 has only these two settings"
                n = len(asked["text"])
                tone = f"sine=f=220:d={n * 0.05:.2f},adelay=400|400,apad=pad_dur=0.6"
                mp3 = subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", tone, "-f", "mp3", "-"],
                                     check=True, capture_output=True).stdout  # fmt: skip
                return self.answer(200, {"audio_base64": base64.b64encode(mp3).decode(), "alignment": {
                    "characters": list(asked["text"]),
                    "character_start_times_seconds": [0.4 + i * 0.05 for i in range(n)],
                    "character_end_times_seconds": [0.45 + i * 0.05 for i in range(n)]}})  # fmt: skip

            def session(self, path):
                s = brain.sessions.get(path.rsplit("/", 1)[1])
                if s is None:
                    self.take(bytearray())
                    return self.answer(404)
                if "*" not in self.headers["Content-Range"]:
                    start = int(re.match(r"bytes (\d+)", self.headers["Content-Range"]).group(1))
                    assert start == len(s["data"]), "resumed from the wrong place"
                    if not self.take(s["data"]):
                        return None
                if len(s["data"]) < s["size"]:
                    held = {"Range": f"bytes=0-{len(s['data']) - 1}"} if s["data"] else {}
                    return self.answer(308, **held)
                if s["id"] is None:
                    s["id"] = f"yt{len(brain.videos) + 1}"
                    brain.videos[s["id"]] = s["meta"]
                    if brain.lose_reply:
                        brain.lose_reply = False
                        return self.hang_up()
                return self.answer(200, {"id": s["id"]})

            def reel_bytes(self, video):
                reel = brain.reels[video]
                assert int(self.headers["offset"]) == len(reel["data"]), "resumed from the wrong place"
                reel["size"] = int(self.headers["file_size"])
                return self.answer(200, {"success": True}) if self.take(reel["data"]) else None

            def reel_step(self, form):
                if brain.expired:
                    return self.answer(400, {"error": {"code": 190, "message": "expired"}})
                if form["upload_phase"] == "start":
                    video = f"fb{len(brain.reels) + 1}"
                    brain.reels[video] = {"data": bytearray(), "size": -1, "state": None, "form": None}
                    return self.answer(200, {"video_id": video})
                brain.reels[form["video_id"]].update(state=form["video_state"], form=form)
                return self.answer(200, {"success": True})

            do_GET = do_POST = do_PUT = handle_any

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.server.daemon_threads = True
        self.url = f"http://127.0.0.1:{self.server.server_port}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()
