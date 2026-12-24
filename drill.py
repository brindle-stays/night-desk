"""A fire drill for the ladder: python drill.py   or   python drill.py --thirty

Every step that asks Claude is tried once, for real, before a night needs it.
"""
import argparse
import asyncio
import json
import textwrap

import anthropic

import desk
import ladder
import settings

QUESTION = [{"role": "user", "content": "A drill. Answer with one word: ready."}]
SAVED = settings.FOLDER / "saved" / "thirty.json"


async def try_step(step):
    """The desk's own request, changed by this step and by nothing else."""
    usual = settings.for_claude(desk.HANDBOOK, desk.TOOL_LIST, QUESTION)
    request = usual | step()
    try:
        await desk.claude.messages.create(**request)
        said = "ready"
    except anthropic.APIStatusError as error:
        said = f"{error.status_code}, {error.body['error']['message']}"
    print(f"{step.__name__}, {request['model']}")
    print(textwrap.fill(said, 88, initial_indent="    ", subsequent_indent="    "))


async def main():
    print("fire drill, real Claude\n")
    for step in (ladder.other_model, ladder.more_room):
        await try_step(step)


def show_thirty():
    """The saved run: thirty messages of the storm, checked in the data by code."""
    saved = json.loads(SAVED.read_text(encoding="utf-8"))
    print(f"saved run of {saved['day']}: 30 storm messages, real Claude\n")
    for run in saved["runs"]:
        print(f"{run['model']:<18} {run['solved']} of {run['of']} solved, "
              f"{run['seconds']:.0f} seconds a message, {run['cents']:.1f} cents")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--thirty", action="store_true", help="show the saved run")
    if parser.parse_args().thirty:
        show_thirty()
    else:
        asyncio.run(main())
