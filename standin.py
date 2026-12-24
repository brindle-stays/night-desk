"""A stand-in for Claude that plays one fault: python standin.py overload

In another terminal: python ask.py --standin
"""
import argparse
import itertools
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import standin_replies as says
from standin_play import events, play

PORT = 8600
numbers = itertools.count(1)


class StandIn(BaseHTTPRequestHandler):
    """One request in, one reply out: the fault, or a plain good answer."""

    protocol_version = "HTTP/1.1"
    fault, times = "fine", 1_000_000

    def do_POST(self):
        number = next(numbers)
        self.request_id = f"req_standin_{number:06}"
        asked = json.loads(self.rfile.read(int(self.headers["content-length"])))
        fault = self.fault if number <= self.times else "fine"
        print(f"stand-in: request {number}, {len(asked['messages'])} messages, "
              f"plays {fault}", flush=True)
        if fault in says.ERRORS:
            self.send_error_reply(*says.ERRORS[fault])
        elif asked.get("stream"):
            self.send_stream(events(asked, fault))
        else:
            self.send_json(200, play(asked, fault), {})

    def send_error_reply(self, status, kind, message, code, wait):
        body = says.error(kind, message, code, self.request_id)
        self.send_json(status, body, {"retry-after": wait} if wait else {})

    def send_json(self, status, body, headers):
        data = json.dumps(body).encode("utf-8")
        self.send_head(status, "application/json",
                       headers | {"content-length": len(data)})
        self.end_headers()
        self.wfile.write(data)

    def send_stream(self, parts):
        """Server-sent events. `None` means: the line goes dead here."""
        self.send_head(200, "text/event-stream", {})
        self.send_header("transfer-encoding", "chunked")
        self.end_headers()
        for part in parts:
            if part is None:
                self.close_connection = True
                return
            data = f"event: {part['type']}\ndata: {json.dumps(part)}\n\n".encode()
            self.wfile.write(b"%x\r\n%b\r\n" % (len(data), data))
        self.wfile.write(b"0\r\n\r\n")

    def send_head(self, status, kind, headers):
        self.send_response(status)
        self.send_header("content-type", kind)
        self.send_header("request-id", self.request_id)
        for name, value in (says.METERS | headers).items():
            self.send_header(name, str(value))

    def log_message(self, *_):
        """do_POST has printed enough."""


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("fault", choices=says.FAULTS)
    parser.add_argument("--times", type=int, default=StandIn.times,
                        help="so often, then answer well")
    chosen = parser.parse_args()
    StandIn.fault, StandIn.times = chosen.fault, chosen.times
    print(f"stand-in: plays {chosen.fault} on port {PORT}")
    ThreadingHTTPServer(("localhost", PORT), StandIn).serve_forever()
