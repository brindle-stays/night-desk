"""Ask the Night Desk with one part taken away: python without.py loop

It works on a copy of the data and saves nothing, so there is nothing to undo.
"""
import asyncio
import sys

import ask
import casebook
import database
import settings
import tools


def without_the_loop():
    """One request, and nobody asks again."""
    settings.MAX_ROUNDS = 1


def without_the_tools():
    """Every tool is still listed, and none of them answers."""
    for name in tools.TOOLS:
        tools.TOOLS[name] = no_answer


def without_the_data():
    """One row is missing: the news that the coast road is closed."""
    database.change("DELETE FROM closures WHERE road = 'coast road'")


async def no_answer(**values):
    return {"error": "This tool does not answer."}


PARTS = {
    "loop": without_the_loop,
    "tools": without_the_tools,
    "data": without_the_data,
}

if __name__ == "__main__":
    part = sys.argv.pop(1)
    casebook.saving = False
    database.use(database.copy())
    PARTS[part]()
    print(f"The {part} taken away. ", end="")
    asyncio.run(ask.main())
