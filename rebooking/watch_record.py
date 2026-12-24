"""The record while it grows: python rebooking/watch_record.py

Give it a terminal of its own. It is another program, so it is still there when the
agent is gone. Ctrl+C ends it.
"""
import asyncio

import desk_folder  # noqa: F401

import clock
from rebooking import events


async def main():
    shown = 0
    while True:
        found = events.read()
        if len(found) < shown:
            shown = 0
            print()  # a new night has begun
        for event in found[shown:]:
            print(events.line(event, found[0]["second"]), flush=True)
        shown = len(found)
        await clock.pause(0.2)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
