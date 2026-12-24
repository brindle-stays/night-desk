"""One agent against a lead with three helpers, on the same job.
python rebooking/lead.py one          one family, Nora Blake's
python rebooking/lead.py many         twelve families at once
Add --saved to see the last runs again, free of charge.
"""
import argparse
import asyncio

import desk_folder  # noqa: F401
from claude_agent_sdk import AgentDefinition

import database
import settings
from rebooking import agent, fits, hands, night, saved

FAMILIES = """
    SELECT b.id FROM bookings b JOIN homes h ON h.id = b.home
    WHERE h.road = 'coast road' AND b.first_night <= ? AND b.last_night >= ?
    ORDER BY b.id = 'BR-4471' DESC, b.id LIMIT 12
"""
HELPERS = {
    "one": {"by_distance": "Search with the size of the party only. Read the manuals "
                           "from the nearest home on, until one fits.",
            "by_needs": "Search with every need of the family. Read those manuals.",
            "by_manual": "Search with the size of the party only. Read all six manuals "
                         "and look for steps, faults and the car."},
    "many": {"finder": "Find homes for the families you are given."},
}


def team(job):
    """Every helper starts empty. Its prompt is here, its brief comes from the lead."""
    return {
        name: AgentDefinition(
            description=how, model=settings.MODEL, tools=["mcp__desk"],
            prompt=f"{agent.brief('finder.md')}\n{how} Send back facts, with the "
                   "numbers from the manual: miles, steps, heating, charger.")
        for name, how in HELPERS[job].items()
    }


async def find(job, with_team):
    """The same order for both. The lead is told to use its helpers, by name."""
    name = {"one": "one_family", "many": "many_families"}[job]
    families = [row["id"] for row in database.rows(FAMILIES, night.NIGHT, night.NIGHT)]
    order, more = agent.brief(f"{name}.md").format(bookings=", ".join(families)), {}
    if with_team:
        order += agent.brief(f"{name}_team.md")
        more = {"tools": ["Agent"], "agents": team(job),
                "allowed_tools": ["mcp__desk", "Agent"]}
    chosen = agent.options(
        agent.brief("finder.md"), mcp_servers={"desk": hands.server()},
        output_format=agent.form("homes.json"), **more)
    result = await agent.run(order, chosen)
    homes = {one["booking"]: one["home"] for one in result.form["homes"]}
    return saved.plain(result) | {
        "who": "lead and helpers" if with_team else "one agent",
        "homes": homes, "wrong": fits.together(homes), "families": len(homes)}


def show(row):
    good = row["families"] - len(row["wrong"])
    print(f"{row['who']:<17}{row['seconds']:3.0f} s {row['tokens_in']:8,} tokens in "
          f"{row['tokens_out']:7,} out {row['cents']:5.1f} cents  "
          f"{good} of {row['families']} fit")


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("job", choices=["one", "many"])
    asked = saved.command_line(parser)
    night.in_memory()
    kinds = [lambda: find(asked.job, with_team=False),
             lambda: find(asked.job, with_team=True)]
    for row in await saved.rows(f"lead_{asked.job}", asked, kinds):
        show(row)


if __name__ == "__main__":
    asyncio.run(main())
