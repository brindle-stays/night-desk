"""The only file that looks at the clock. The storm replay sets its own time here."""
import asyncio
import time

source = time.time


def now():
    """Seconds, from whichever clock is in use."""
    return source()


async def pause(seconds):
    """Wait, and let the other guests go on meanwhile."""
    await asyncio.sleep(seconds)
