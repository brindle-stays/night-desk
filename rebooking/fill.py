"""Fill the window of one case, and take one of the three ways out. See window.py.

python rebooking/fill.py             the talk grows, relative after relative
python rebooking/fill.py clear       or: summary, fresh
Add --saved to play the last run again, free of charge.
"""
import argparse
import asyncio
import json

import desk_folder  # noqa: F401

import clock
import settings
from rebooking import night, saved, ways_out
from rebooking.long_case import FACTS, talk

FULL = 8  # relatives
WAYS = {"clear": ways_out.clear, "summary": ways_out.summarize,
        "fresh": ways_out.start_fresh}
STATE = night.RUN / "window.json"  # the page in the browser reads this file


async def grow():
    """After every second relative we ask what Claude still knows."""
    for relatives in range(0, FULL + 1, 2):
        found = await ways_out.what_is_left(talk(relatives), {})
        yield {"step": f"{relatives} relatives"} | found


async def way_out(name):
    before = await ways_out.what_is_left(talk(FULL), {})
    yield {"step": "full"} | before
    after, more, cost = await WAYS[name](talk(FULL))
    found = await ways_out.what_is_left(after, more)
    yield {"step": name} | found | {"cents": found["cents"] + cost}


async def play(name):
    """The steps of a saved run, slowly enough to watch."""
    file = saved.FOLDER / f"{name}.json"
    kept = json.loads(file.read_text(encoding="utf-8"))
    print(f"saved run of {kept['day']}, {kept['model']}")
    for row in kept["rows"]:
        await clock.pause(1.5)
        yield row


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("way", nargs="?", default="grow", choices=["grow", *WAYS])
    parser.add_argument("--small", action="store_true", help="on Haiku, for a cent")
    asked = saved.command_line(parser)
    if asked.small:
        settings.MODEL, settings.THINKING = settings.SECOND_MODEL, {"type": "disabled"}
    night.in_memory()
    night.RUN.mkdir(exist_ok=True)
    name = f"window_{asked.way}{'_small' if asked.small else ''}"
    source = play(name) if asked.saved else (
        grow() if asked.way == "grow" else way_out(asked.way))
    rows = []
    async for row in source:
        rows.append(row)
        STATE.write_text(json.dumps(row), encoding="utf-8")
        print(f"{row['step']:<13}{row['tokens']:7,} tokens in the window   knows "
              f"{sum(row['known'])} of {len(FACTS)}   {row['cents']:.1f} cents")
    if not asked.saved:
        saved.write(name, rows)


if __name__ == "__main__":
    asyncio.run(main())
