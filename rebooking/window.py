"""One page: how full the window is, and what Claude still knows of the case.

python rebooking/window.py      then open http://localhost:8710 and start fill.py
"""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import desk_folder  # noqa: F401

from rebooking import night
from rebooking.long_case import FACTS
from rebooking.ways_out import ROOM

PORT = 8710
PAGE = Path(__file__).with_name("window.html")
STATE = night.RUN / "window.json"  # fill.py writes it after every step
EMPTY = {"step": "empty", "tokens": 0, "known": [False] * len(FACTS)}


def state():
    """What the page shows now."""
    try:
        now = json.loads(STATE.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        now = EMPTY
    return {"room": ROOM, "facts": list(FACTS), "step": now["step"],
            "tokens": now["tokens"], "known": now["known"]}


class Window(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/state":
            self._send("application/json", json.dumps(state()))
        elif self.path == "/":
            self._send("text/html", PAGE.read_text(encoding="utf-8"))
        else:
            self.send_error(404)

    def _send(self, kind, text):
        body = text.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", f"{kind}; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_):
        """Quiet: the terminal is on screen."""


if __name__ == "__main__":
    STATE.unlink(missing_ok=True)
    print(f"http://localhost:{PORT}")
    ThreadingHTTPServer(("127.0.0.1", PORT), Window).serve_forever()
