"""Tracing in the desk: off by itself, and then it changes nothing."""
import json
import socket

import fake_claude
import fast_time

import desk
import tools
import tracing
import whole_case


def test_without_a_viewer_nothing_is_traced():
    with socket.socket() as line:  # a port on which surely nobody listens
        line.bind(("localhost", 0))
        before, tracing.PORT = tracing.PORT, line.getsockname()[1]
        whole_case.start_if_watched()
        tracing.PORT = before
    assert not tracing.on
    fake_claude.play(fake_claude.good())
    case = fast_time.run(desk.handle(dict(fake_claude.MESSAGE)))
    assert case["answer"] == "Hello Nora." and "trace" not in case


def test_a_manual_in_pieces_gets_its_span_too():
    async def plain(name, values):
        return [{"type": "search_result"}]
    tracing.on = True
    try:
        assert fast_time.run(tracing.tool_step(plain)("read_manual", {})) == [
            {"type": "search_result"}]
    finally:
        tracing.on = False


def test_the_helper_and_the_finder_stay_outside():
    """The storm and the plain desk move a guest without asking anybody else."""
    move = {"booking": "BR-4471", "home": "Orchard Lodge"}
    moved = json.loads(fast_time.run(tools.run("move_guest", move)))
    assert moved["to"] == "Orchard Lodge"
