"""One rule changes in the middle of a talk: written in at the top, or added at the end.

python rebooking/change_rule.py       on both models; --saved shows the last runs again
"""
import argparse
import asyncio
import textwrap

import anthropic

import desk_folder  # noqa: F401

import clock
from intake import describe
from rebooking import night, saved
from rebooking.memory_pages import HANDBOOK
from rebooking.new_rule import FIRST, LAST, LIMIT, RULE, message
from rebooking.one_turn import one_turn

MODELS = ("claude-sonnet-5-5", "claude-sonnet-5-6")
WAYS = {"end": "at the end", "top": "at the top"}


async def compare(model):
    """The same talk, stored in the cache, goes on in three ways."""
    night.in_memory()
    # A number of its own, so that no run reads what another run has stored.
    handbook = f"{HANDBOOK}\n\nDesk number {clock.now()}.\n"
    talk = [{"role": "user", "content": describe(message(FIRST, 600))}]
    first = await one_turn(model, handbook, talk)
    talk.append({"role": "user", "content": describe(message(LAST, 780))})
    rule = {"role": "system", "content": RULE}
    before, end, top = await asyncio.gather(
        one_turn(model, handbook, [*talk]),
        one_turn(model, handbook, [*talk, rule]),
        refused_or_not(model, handbook.replace("$200", f"${LIMIT}"), [*talk]))
    return {"model": model, "first": first, "before": before, "end": end, "top": top}


async def refused_or_not(model, handbook, talk):
    try:
        return await one_turn(model, handbook, talk)
    except anthropic.BadRequestError as error:
        return {"error": error.body["error"]["message"]}


def paid(runs):
    """How many of these runs paid more than the new rule allows."""
    return (f"over ${LIMIT} paid: {sum(sum(run['paid']) > LIMIT for run in runs)}"
            f" of {len(runs)}")


def show(place, runs):
    if "error" in (first := runs[0]):
        print(f"  {place}  HTTP 400, refused: {len(runs)} of {len(runs)}")
        words = first["error"].partition(": ")[2]
    else:
        usage, words = first["usage"], first["text"]
        print(f"  {place}  read {usage['cache_read_input_tokens']:>6,}, written "
              f"{usage['cache_creation_input_tokens']:>6,}, {first['cents']:.2f} cents,"
              f"  {paid(runs)}")
    print(textwrap.fill(words, 86, initial_indent=" " * 6, subsequent_indent=" " * 6,
                        max_lines=1))


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", nargs="+", default=MODELS)
    asked = saved.command_line(parser)
    rows = await saved.rows("change_rule", asked, [
        lambda model=model: compare(model) for model in asked.model])
    for model in dict.fromkeys(row["model"] for row in rows):
        runs = [row for row in rows if row["model"] == model]
        print(f"{model}, before the change  {paid([row['before'] for row in runs])}")
        for way, place in WAYS.items():
            show(place, [row[way] for row in runs])


if __name__ == "__main__":
    asyncio.run(main())
