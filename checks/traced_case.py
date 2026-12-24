"""One traced case with written-down replies: the desk and the home finder together."""
import contextlib
import io
import tempfile
import threading
from http.server import HTTPServer
from pathlib import Path
from types import SimpleNamespace

import fake_claude
import fast_time

import ask_finder
import desk
import home_finder
import record
import settings
import span_file
import trace_case
import tracing

HERE = Path(tempfile.mkdtemp())
tracing.FOLDER = HERE / "spans"
record.NUMBERS, record.WORDS = HERE / "numbers.jsonl", HERE / "words"
tracing.start("night-desk", viewer=False)
tracing.on = False  # the other checks run without it

# The spans are the point here, so the finder answers without a search.
home_finder.homes = SimpleNamespace(find=lambda **asked: {"homes": []})
SERVER = HTTPServer(("localhost", 0), home_finder.HomeFinder)
ask_finder.ADDRESS = f"http://localhost:{SERVER.server_port}/find"
threading.Thread(target=SERVER.serve_forever, daemon=True).start()


def quiet():
    return contextlib.redirect_stdout(io.StringIO())


def use(name, **values):
    return {"type": "tool_use", "id": f"use_{name}", "name": name, "input": values}


FIND = use("find_home", night="2027-02-12", near="Gull House", needs=["no steps"])
MOVE = use("move_guest", booking="BR-4471", home="Orchard Lodge")


def asks(*uses):
    return fake_claude.good(list(uses), "tool_use")


def case(*replies, lose_number=False):
    """The case and its spans. Afterwards the desk is as it was: other checks follow."""
    trace_case.set_up(lose_number)
    tracing.on = True
    fake_claude.play(*replies)
    try:
        with quiet():
            done = fast_time.run(desk.handle(dict(fake_claude.MESSAGE)))
    finally:
        tracing.on = settings.HOME_FINDER = settings.HELPER = False
    return done, span_file.read(tracing.FOLDER, done["trace"])
