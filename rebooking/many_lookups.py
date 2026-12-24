"""Twenty small lookups: one by one, together in one turn, or inside one program.

python rebooking/many_lookups.py
"""
import argparse
import asyncio

import anthropic

import desk_folder  # noqa: F401

import clock
import homes
import prices
import settings
from rebooking import fits, night, saved
from rebooking.lookup_ways import WAYS

claude = anthropic.AsyncAnthropic()


def twenty():
    return night.free_homes()[:20]


def add(row, reply, model):
    usage = reply.usage.to_dict()
    row["calls"] += 1
    row["tokens"] += prices.tokens_in(usage)
    row["cents"] += prices.cents(model, usage)


async def solve(way, model):
    names = ", ".join(home["name"] for home in twenty())
    talk = [{"role": "user", "content": f"Which of these homes have no steps and no "
             f"known fault? Read the manual of each. End with one line that begins "
             f"with 'Homes:' and holds only their names. {names}"}]
    row = {"way": way, "calls": 0, "tokens": 0, "cents": 0}
    start, box = clock.now(), {}
    while True:
        reply = await claude.messages.create(
            model=model, max_tokens=8_000, messages=talk,
            cache_control={"type": "ephemeral"}, **WAYS[way], **box)
        add(row, reply, model)
        if reply.container:
            box = {"container": reply.container.id}
        asked = [block for block in reply.content if block.type == "tool_use"]
        if not asked:
            break
        talk += [{"role": "assistant", "content": reply.content},
                 {"role": "user", "content": [answer(block) for block in asked]}]
    text = "".join(block.text for block in reply.content if block.type == "text")
    last = text.replace("*", "").rsplit("Homes:", 1)[-1]
    said = {name.strip(" .\n") for name in last.split(",")}
    right = {home["name"] for home in twenty() if fits.good_door_and_no_fault(home)}
    return row | {"seconds": clock.now() - start, "right": said == right, "text": text}


def answer(block):
    manual = homes.by_name(block.input["home"])["manual"]
    return {"type": "tool_result", "tool_use_id": block.id, "content": manual}


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default=settings.SECOND_MODEL)
    asked = saved.command_line(parser)
    settings.MODEL = asked.model
    night.in_memory()
    for row in await saved.rows("many_lookups", asked, [
            lambda way=way: solve(way, asked.model) for way in WAYS]):
        right = "right" if row["right"] else "wrong"
        print(f"{row['way']:<15}{row['calls']:3} requests {row['tokens']:7,} tokens "
              f"{row['seconds']:5.1f} s {row['cents']:5.2f} cents  {right}")


if __name__ == "__main__":
    asyncio.run(main())
