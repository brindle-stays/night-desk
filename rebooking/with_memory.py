"""Nora's family again. This time the agent reads the pages of earlier nights first.

python rebooking/with_memory.py      --saved shows the last runs again
"""
import argparse
import asyncio
import textwrap

import desk_folder  # noqa: F401

from rebooking import agent, fits, hands, memory_pages, night, saved


async def find():
    system = f"{agent.brief('finder.md')}\n{memory_pages.for_claude()}"
    result = await agent.run(agent.brief("remember.md"), agent.options(
        system, mcp_servers={"desk": hands.server()},
        output_format=agent.form("one_home.json")))
    home = result.form["home"]
    wrong = fits.problems(night.NORA, home)
    return saved.plain(result) | {"home": home, "wrong": wrong}


async def main():
    asked = saved.command_line(argparse.ArgumentParser())
    night.in_memory()
    pages = [page["file"].stem for page in memory_pages.all_pages()]
    print("pages in memory:", ", ".join(pages))
    name = "memory_wrong_note" if "night-desk--tern-house" in pages else "memory_clean"
    found = await saved.rows(name, asked, [find])
    for row in found:
        print(f"{row['home']:<16}{', '.join(row['wrong']) or 'fits'}")
    print(f"\n{textwrap.fill('why: ' + found[0]['form']['why'], 88)}")
    if tell := found[0]["form"].get("tell_the_guest"):
        print(textwrap.fill(f"tell the guest: {tell}", 88))


if __name__ == "__main__":
    asyncio.run(main())
