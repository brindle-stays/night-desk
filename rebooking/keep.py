"""After the shift: which of its notes does a later night still have to know?

python rebooking/keep.py      --saved uses the last answer again, and costs nothing
"""
import argparse
import asyncio

import desk_folder  # noqa: F401

import settings
from rebooking import agent, memory_pages, saved

SHIFTS = settings.FOLDER / "rebooking" / "shifts"


def notes_of(file):
    """Each note has three parts: what it is about, its source, and the words."""
    for block in file.read_text(encoding="utf-8").strip().split("\n\n"):
        about, source, text = block.split("\n", 2)
        yield {"about": about.removeprefix("about: "),
               "source": source.removeprefix("source: "), "text": text}


async def decide(file):
    """Claude reads the notes and the rules. It decides, and it writes nothing."""
    result = await agent.run(file.read_text(encoding="utf-8"), agent.options(
        agent.brief("keep.md"), output_format=agent.form("keep.json")))
    return saved.plain(result)


async def main():
    asked = saved.command_line(argparse.ArgumentParser())
    file = max(SHIFTS.glob("*.md"))
    settings.TODAY = file.stem
    print(f"the shift of {file.stem}")
    [row] = await saved.rows("keep", asked, [lambda: decide(file)])
    for note, answer in zip(notes_of(file), row["form"]["notes"], strict=True):
        print(f"{'page' if answer['page'] else 'no page':<9}{note['about']}")
        print(f"{'':<9}{answer['reason']}")
        if answer["page"]:
            memory_pages.write("night desk", **note)


if __name__ == "__main__":
    asyncio.run(main())
