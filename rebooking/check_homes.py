"""A job with a lot to read: 721 manuals, about 197,000 tokens. One agent or a team?

python rebooking/check_homes.py            add --saved to see the last runs again
"""
import argparse
import asyncio

import desk_folder  # noqa: F401
from claude_agent_sdk import (
    AgentDefinition, SdkMcpTool, ToolAnnotations, create_sdk_mcp_server,
)

import settings
from rebooking import agent, fits, night, saved

# Without this, a result of more than 50,000 characters is put aside in a file.
LONG = ToolAnnotations(readOnlyHint=True, maxResultSizeChars=200_000)


async def read_town(values):
    pages = [home["manual"] for home in night.free_homes()
             if home["town"] == values["town"]]
    text = "\n\n".join(pages) or "No such town."
    return {"content": [{"type": "text", "text": text}]}


async def check(with_team):
    towns = sorted({home["town"] for home in night.free_homes()})
    order = agent.brief("check_homes.md").format(towns=", ".join(towns))
    tool = SdkMcpTool("read_town", "The manuals of all free homes in one town.",
                      {"town": str}, read_town, LONG)
    more = {}
    if with_team:
        order += agent.brief("check_homes_team.md")
        reader = AgentDefinition(
            description="Reads the manuals of a few towns and reports the wrong homes.",
            prompt=agent.brief("reader.md"), model=settings.MODEL, tools=["mcp__desk"])
        more = {"tools": ["Agent"], "agents": {"reader": reader},
                "allowed_tools": ["mcp__desk", "Agent"]}
    result = await agent.run(order, agent.options(
        agent.brief("reader.md"), output_format=agent.form("wrong_homes.json"),
        mcp_servers={"desk": create_sdk_mcp_server("desk", tools=[tool])}, **more))
    return saved.plain(result) | {
        "who": "lead and helpers" if with_team else "one agent"} | count(result.form)


def count(form):
    """Found and right, missed, and named without a reason."""
    right = fits.wrong_tonight()
    said = {kind: set(form[kind]) for kind in right}
    return {"found": sum(len(said[kind] & right[kind]) for kind in right),
            "missed": sum(len(right[kind] - said[kind]) for kind in right),
            "without_reason": sum(len(said[kind] - right[kind]) for kind in right)}


KINDS = {"alone": lambda: check(with_team=False), "team": lambda: check(with_team=True)}


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("who", nargs="?", default="both", choices=["both", *KINDS])
    parser.add_argument("--model", default="claude-haiku-5-5")
    asked = saved.command_line(parser)
    settings.MODEL = asked.model
    night.in_memory()
    chosen = [kind for who, kind in KINDS.items() if asked.who in (who, "both")]
    rows = await saved.rows(f"check_homes_{asked.model}", asked, chosen)
    for row in sorted(rows, key=lambda row: row["who"], reverse=True):
        print(f"{row['who']:<17}{row['seconds']:3.0f} s {row['cents']:5.1f} cents  "
              f"found {row['found']:>3}  missed {row['missed']}  "
              f"named without a reason {row['without_reason']}")


if __name__ == "__main__":
    asyncio.run(main())
