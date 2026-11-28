"""Serve the course website, and pass speech requests to VoiceStudio (standard library only).

    python web/serve.py              # http://127.0.0.1:8767
    python web/serve.py --open       # ... and open it in the default browser
    python web/serve.py --port 8800

Two jobs:
* it serves site/ as static files (run `python web/build.py` first);
* it forwards an allow-listed set of /tts/api/... requests to VoiceStudio-web
  (E:\\Tools\\VoiceStudio-web, default http://127.0.0.1:3910), which drives the VoiceStudio engine.

Why a proxy: the browser can't call VoiceStudio-web or VoiceStudio directly from these pages.
VoiceStudio-web sends no CORS headers, and VoiceStudio refuses state-changing requests from other
sites' pages. Calls through this server are same-origin.

The proxy is deliberately narrow:
* only the routes below, with IDs checked against VoiceStudio-web's own patterns;
* request bodies of at most 128 KB;
* only Content-Type is forwarded: no Origin, Referer or Cookie, and Host is loopback;
* it listens on 127.0.0.1 only.

Environment:
  VOICESTUDIO_WEB_URL   where VoiceStudio-web listens (default http://127.0.0.1:3910)
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
import webbrowser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

SITE = Path(__file__).resolve().parent.parent / "site"
UPSTREAM = os.environ.get("VOICESTUDIO_WEB_URL", "http://127.0.0.1:3910").rstrip("/")
MAX_BODY = 128 * 1024
TIMEOUT = 180            # seconds: the first request after VoiceStudio starts waits ~30 s for the model

_ID = r"[\w-]{1,80}"
GET_ROUTES = [re.compile(p) for p in (
    r"/api/status",
    r"/api/templates/facets",
    r"/api/templates",
    rf"/api/templates/{_ID}/preview",
    r"/api/voices",
    rf"/api/voices/{_ID}/sample",
    r"/api/audio/[0-9a-f]{32}\.mp3",
)]
POST_ROUTES = [re.compile(r"/api/speak")]
QUERY_OK = re.compile(r"[\w\-.~%+=&]*")       # template filters: plain query strings only


class Handler(SimpleHTTPRequestHandler):
    server_version = "CourseSite/1.0"

    # ------------------------------------------------------------------ static files
    def end_headers(self):
        self.send_header("X-Content-Type-Options", "nosniff")
        super().end_headers()

    def log_message(self, fmt, *args):         # quieter: only errors and speech requests
        if len(args) < 2 or str(args[1]).startswith(("4", "5")) or "/tts/" in str(args[0]):
            super().log_message(fmt, *args)

    # ------------------------------------------------------------------ proxy
    def do_GET(self):
        if self.path.startswith("/tts/"):
            return self.proxy("GET")
        return super().do_GET()

    def do_HEAD(self):
        if self.path.startswith("/tts/"):
            return self.reply(405, {"detail": "Method not allowed."})
        return super().do_HEAD()

    def do_POST(self):
        if self.path.startswith("/tts/"):
            return self.proxy("POST")
        return self.reply(405, {"detail": "Method not allowed."})

    def reply(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def proxy(self, method):
        parts = urlsplit(self.path)
        path = parts.path[len("/tts"):]
        routes = GET_ROUTES if method == "GET" else POST_ROUTES
        if ".." in parts.path or not any(r.fullmatch(path) for r in routes):
            return self.reply(404, {"detail": "Not a speech route."})
        if parts.query and (method != "GET" or not QUERY_OK.fullmatch(parts.query)):
            return self.reply(400, {"detail": "Unexpected query."})
        body = None
        if method == "POST":
            if (self.headers.get("Content-Type") or "").split(";")[0].strip() != "application/json":
                return self.reply(415, {"detail": "JSON only."})
            try:
                length = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                return self.reply(400, {"detail": "Bad length."})
            if length > MAX_BODY:
                return self.reply(413, {"detail": "Too much text at once."})
            body = self.rfile.read(length)
        url = UPSTREAM + path + (f"?{parts.query}" if parts.query else "")
        headers = {"Accept": self.headers.get("Accept") or "*/*"}
        if body is not None:
            headers["Content-Type"] = "application/json"
        req = urllib.request.Request(url, data=body, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
                self.relay(r.status, r.headers, r.read())
        except urllib.error.HTTPError as e:
            self.relay(e.code, e.headers, e.read())
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if path == "/api/status":
                return self.reply(200, {"state": "offline",
                                        "message": f"VoiceStudio-web is not running at {UPSTREAM}."})
            reason = getattr(e, "reason", e)
            self.reply(503, {"detail": f"VoiceStudio-web is not reachable ({reason})."})

    def relay(self, status, headers, data):
        self.send_response(status)
        for h in ("Content-Type", "Retry-After", "Cache-Control"):
            if headers.get(h):
                self.send_header(h, headers[h])
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--port", type=int, default=8767)
    ap.add_argument("--open", action="store_true", help="open the site in the default browser")
    args = ap.parse_args()
    if not (SITE / "index.html").exists():
        sys.exit(f"{SITE} has no index.html: run `python web/build.py` first.")
    server = ThreadingHTTPServer(("127.0.0.1", args.port), partial(Handler, directory=str(SITE)))
    url = f"http://127.0.0.1:{args.port}/"
    print(f"Course site: {url}  (speech via {UPSTREAM})", flush=True)
    if args.open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
