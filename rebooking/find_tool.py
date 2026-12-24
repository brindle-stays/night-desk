"""192 tools: all of them in the window, or found by name when one is needed.

python rebooking/find_tool.py       five questions, both ways
"""
import argparse
import asyncio

import anthropic

import desk_folder  # noqa: F401

import prices
import settings
from rebooking import connectors, night, saved

QUESTIONS = {
    "The shower in Fern Cottage is broken since noon. Tell the owner, Ruth Keller.":
        "ruth_keller__report_damage",
    "Is Gull House of Longshore Homes cleaned?": "longshore_homes__cleaning_status",
    "Show me BR-7710, it is in the system of Farrow Retreats.":
        "farrow_retreats__get_booking",
    "Hold a home for us: Old Nettle Cabin, owner Aldwin Homes, for 2027-03-19.":
        "aldwin_homes__hold_home",
    "Which nights in May 2027 are free at Plum House? The owner is Gale Cottages.":
        "gale_cottages__list_free_nights",
}
SEARCH = {"type": "tool_search_tool_bm25_20251119", "name": "tool_search_tool_bm25"}
claude = anthropic.AsyncAnthropic()


def ways():
    """With search, all definitions are still sent. They only stay out of the window."""
    tools = connectors.all_tools()
    later = [tool | {"defer_loading": True} for tool in tools]
    return {"all in the window": tools, "found when needed": [SEARCH, *later]}


async def ask(way, tools, question, right, model):
    reply = await claude.messages.create(
        model=model, max_tokens=1_000, tools=tools,
        messages=[{"role": "user", "content": question}])
    usage = reply.usage.to_dict()
    called = [block.name for block in reply.content if block.type == "tool_use"]
    return {"way": way, "question": question, "right": called[:1] == [right],
            "called": called, "tokens": prices.tokens_in(usage),
            "cents": prices.cents(model, usage)}


async def count(tools, model):
    """How many tokens the tools take before anybody has asked anything. It is free."""
    counted = await claude.messages.count_tokens(
        model=model, tools=tools, messages=[{"role": "user", "content": "Hello"}])
    return counted.input_tokens


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default=settings.SECOND_MODEL)
    asked = saved.command_line(parser)
    night.in_memory()
    settings.MODEL = asked.model
    rows = await saved.rows("find_tool", asked, [
        lambda way=way, tools=tools, q=q, right=right:
        ask(way, tools, q, right, asked.model)
        for way, tools in ways().items() for q, right in QUESTIONS.items()])
    for way, tools in ways().items():
        mine = [row for row in rows if row["way"] == way]
        tokens = sorted(row["tokens"] for row in mine)
        start = "" if asked.saved else f"empty: {await count(tools, asked.model):,}  "
        print(f"{way}   {start}first question: {tokens[0]:,} to {tokens[-1]:,} tokens  "
              f"right tool: {sum(row['right'] for row in mine)} of {len(mine)}")


if __name__ == "__main__":
    asyncio.run(main())
