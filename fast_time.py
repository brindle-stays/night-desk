"""Time that jumps. Nobody waits, and everything still happens in its order.

The checks and the storm replay run in it: an hour of the desk takes seconds.
"""
import asyncio
import selectors
from concurrent.futures import Future, ThreadPoolExecutor

import clock


class _Jump(selectors.SelectSelector):
    """When all tasks wait, the loop comes here with the seconds to the next event."""

    def __init__(self, start):
        super().__init__()
        self.seconds = start

    def select(self, timeout=None):
        if timeout is None:
            raise RuntimeError("Everybody waits for something that will never happen.")
        self.seconds += max(timeout, 0)  # instead of waiting that long
        return []


class _AtOnce(ThreadPoolExecutor):
    """Work for another thread is done here and now: a jump would not wait for it."""

    def submit(self, work, *values, **named):
        done = Future()
        done.set_result(work(*values, **named))
        return done


def run(main, start=0.0):
    """Like asyncio.run(), with a clock that begins at `start`."""
    jump = _Jump(start)
    loop = asyncio.SelectorEventLoop(jump)
    loop.time = lambda: jump.seconds
    loop.set_default_executor(_AtOnce())
    loop._clock_resolution = 1e-6  # the same on Windows, macOS and Linux
    before, clock.source = clock.source, loop.time
    try:
        with asyncio.Runner(loop_factory=lambda: loop) as runner:
            return runner.run(main)
    finally:
        clock.source = before
