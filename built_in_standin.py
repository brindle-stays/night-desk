"""The stand-in for built_in.py: it does what the official page describes.

A refusal at the first model goes on to a second one. An overload comes back as it is.
"""
import json
from http.server import ThreadingHTTPServer
from threading import Thread

import standin_replies as says
from standin import StandIn
from standin_play import play

SECOND = "claude-sonnet-5"  # the one model that may stand in for Sonnet 5.5


class BuiltIn(StandIn):
    """Not Claude: a small program that answers in the same shapes."""

    def do_POST(self):
        asked = json.loads(self.rfile.read(int(self.headers["content-length"])))
        self.request_id = "req_standin_000001"
        if self.fault in says.ERRORS:
            self.send_error_reply(*says.ERRORS[self.fault])
        elif "fallbacks" in asked:
            self.send_json(200, play(asked | {"model": SECOND}, "fine"), {})
        else:
            self.send_json(200, play(asked, self.fault), {})


def start(fault):
    """The stand-in runs inside this program. Returns its address."""
    BuiltIn.fault = fault
    server = ThreadingHTTPServer(("localhost", 0), BuiltIn)
    Thread(target=server.serve_forever, args=(0.05,), daemon=True).start()
    return f"http://localhost:{server.server_port}"
