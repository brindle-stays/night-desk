"""Watch the search for one family step by step: one agent, or a lead with helpers.

python rebooking/watch.py alone
python rebooking/watch.py team           add --saved to see the last run again, free
"""
import argparse
import asyncio
import json

import desk_folder  # noqa: F401

import settings
from rebooking import agent, hands, lead, night, saved
from rebooking.diary import Diary


async def search(who):
    """The same order for both. Only the lead hears about helpers."""
    order, more = agent.brief("one_family.md"), {}
    if who == "team":
        order += agent.brief("one_family_team.md")
        more = {"tools": ["Agent"], "agents": lead.team("one"),
                "allowed_tools": ["mcp__desk", "Agent"]}
    diary = Diary("lead" if who == "team" else "one agent")
    result = await agent.run(order, agent.options(
        agent.brief("finder.md"), mcp_servers={"desk": hands.server()},
        output_format=agent.form("homes.json"), **more), diary)
    diary.end(result)
    return saved.plain(result) | {"lines": diary.lines, "reports": diary.reports}


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("who", choices=["alone", "team"])
    parser.add_argument("--model", default=settings.MODEL)
    asked = saved.command_line(parser)
    settings.MODEL = asked.model
    night.in_memory()
    file = saved.FOLDER / f"watch_{asked.who}.json"
    if asked.saved:
        kept = json.loads(file.read_text(encoding="utf-8"))
        print(f"saved run of {kept['day']}, {kept['model']}\n")
        return print("\n".join(kept["rows"][0]["lines"]))
    print(f"real Claude, {settings.MODEL}\n")
    saved.write(file.stem, [await search(asked.who)])


if __name__ == "__main__":
    asyncio.run(main())
