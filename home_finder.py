"""The search for a free home as a program of its own: python home_finder.py

The Night Desk, the day desk and the owners' app all ask it, on port 8500.
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

from opentelemetry import context, propagate

import homes
import tracing

PORT = 8500


class HomeFinder(BaseHTTPRequestHandler):
    """POST /find with night, near and needs."""

    def do_POST(self):
        size = int(self.headers["content-length"])
        asked = json.loads(self.rfile.read(size))
        # Which step of which case asks us? The header `traceparent` says it.
        caller = context.attach(propagate.extract(self.headers))
        try:
            with tracing.step("POST /find"):
                with tracing.step("search the free homes") as span:
                    found = homes.find(**asked)
                    span.set_attribute("homes.found", len(found.get("homes", [])))
        finally:
            context.detach(caller)
        self.answer(json.dumps(found).encode("utf-8"))

    def answer(self, data):
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *_):
        """The spans say it better."""


if __name__ == "__main__":
    tracing.start("home-finder")
    print(f"home finder: http://localhost:{PORT}  (Ctrl+C ends it)", flush=True)
    # One question after the other: a search takes milliseconds, and SQLite likes it.
    HTTPServer(("localhost", PORT), HomeFinder).serve_forever()
