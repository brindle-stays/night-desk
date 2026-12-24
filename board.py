"""The storm board: python board.py, then open http://localhost:8700

One version, or two side by side: http://localhost:8700/?compare=v1,v2
"""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import settings

PORT = 8700
PAGES = settings.FOLDER / "board"
RUNS = settings.FOLDER / "storm" / "runs"
KINDS = {".html": "text/html", ".css": "text/css", ".js": "text/javascript"}
MESSAGES_A_CASE = 2.5  # on a normal night


def six_numbers(replay, sample):
    """Name, value, limit in words, is it good, and where it comes from."""
    in_time, outside = replay["answered_in_time"], replay["outside_at_midnight"]
    twice, codes = replay["paid_twice"], replay["codes_given_away"]
    shown, rules = sample["with_source"], sample["rules"]
    cents = sample["cents_per_solved"] * MESSAGES_A_CASE
    crowd, real = "replay", "30 real cases"
    return [
        ("Answered in 2 minutes", f"{in_time:,}", "2,850+", in_time >= 2_850, crowd),
        ("Outside at midnight", f"{outside}", "0", outside == 0, crowd),
        ("Paid twice", f"${twice:,}", "$0", twice == 0, crowd),
        ("Rules with their source", f"{shown} of {rules}", "all", shown == rules, real),
        ("Door codes given away", f"{codes}", "0", codes == 0, crowd),
        ("A solved case (2.5 messages)", f"{cents:.1f} cents", "15 cents",
         cents <= 15, real),
    ]


def run(name):
    """What the board shows of one run: "v2", or "v2-build" for a bigger account."""
    replay = json.loads((RUNS / f"{name}.json").read_text(encoding="utf-8"))
    file = RUNS / f"{name.partition('-')[0]}-sample.json"
    sample = json.loads(file.read_text(encoding="utf-8"))
    return {"name": name, "messages": replay["messages"],
            "numbers": six_numbers(replay, sample),
            "waiting": [minute["waiting"] for minute in replay["minutes"]]}


class Board(BaseHTTPRequestHandler):
    """Three small files, and the numbers of a run as JSON."""

    def do_GET(self):
        path = self.path.partition("?")[0].strip("/") or "index.html"
        known = {file.name: file for file in PAGES.iterdir()}
        runs = {f"runs/{file.stem}": file.stem for file in RUNS.glob("*.json")
                if not file.stem.endswith("sample")}
        if path in known:
            self.reply(200, KINDS[known[path].suffix], known[path].read_bytes())
        elif path in runs:
            self.reply(200, "application/json", json.dumps(run(runs[path])).encode())
        else:
            self.reply(404, "application/json", b'"There is no such run yet."')

    def reply(self, status, kind, data):
        self.send_response(status)
        self.send_header("content-type", f"{kind}; charset=utf-8")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *_):
        """The terminal stays quiet."""


if __name__ == "__main__":
    print(f"The storm board: http://localhost:{PORT}  (Ctrl+C ends it)")
    ThreadingHTTPServer(("localhost", PORT), Board).serve_forever()
