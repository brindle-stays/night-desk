"""One helper and its brief: what isn't in the brief doesn't exist.

python rebooking/helper.py short      the brief that we wrote in a hurry
python rebooking/helper.py full       goal, facts, tools, limits, answer
Add --form: the answer comes in a fixed form, briefs/evidence.json.
"""
import argparse
import asyncio
import textwrap

import desk_folder  # noqa: F401

import homes
from rebooking import agent, fits, hands, night, saved


async def ask(brief, with_form):
    """The helper runs alone here, so that we see exactly what it was told."""
    more = {"output_format": agent.form("evidence.json")} if with_form else {}
    result = await agent.run(brief, agent.options(
        agent.brief("helper.md"), mcp_servers={"desk": hands.server()}, **more))
    home = result.form["home"] if with_form else named_first(result.text)
    wrong = fits.problems(night.NORA, home)
    return saved.plain(result) | {"home": home, "wrong": wrong}


def named_first(text):
    """The home it chose: the first one that stands in its answer."""
    known = {call["home"] for call in homes.find(
        night.NIGHT, "Gull House", ["sleeps 3", "charger"])["homes"]}
    known |= {"Orchard Lodge"}
    return min((name for name in known if name in text), key=text.index, default="none")


def show(row):
    wrong = ", ".join(row["wrong"]) or "fits"
    print(f"{row['home']:<16} for Nora Blake: {wrong:<28}{row['cents']:4.1f} cents")


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("brief", choices=["short", "full"])
    parser.add_argument("--form", action="store_true")
    asked = saved.command_line(parser)
    night.in_memory()
    brief = agent.brief(f"{asked.brief}.md")
    known = "yes" if "wheelchair" in brief else "no"
    print(f"the word wheelchair in the brief: {known}")
    name = f"helper_{asked.brief}{'_form' if asked.form else ''}"
    found = await saved.rows(name, asked, [lambda: ask(brief, asked.form)])
    for row in found:
        show(row)
    last = found[-1]
    print()
    if asked.form:
        for name, value in last["form"].items():
            print(f"{name:<18} {str(value)[:68]}")
    else:
        print(textwrap.fill(last["text"], 86, max_lines=5))


if __name__ == "__main__":
    asyncio.run(main())
