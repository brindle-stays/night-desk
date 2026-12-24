"""30 messages of the storm on real Claude: python storm/sample.py --yes

Numbers 4 and 6 of the board come from here. `--saved` shows the last run for free.
"""
import asyncio
from datetime import date

from project import command_line, for_the_desk, messages, read, write

asked = command_line(yes="really spend the money", saved="show the saved run")

import booking_system  # noqa: E402  (they come from the chosen version)
import casebook  # noqa: E402
import database  # noqa: E402
import desk  # noqa: E402
from storm import outcomes, totals  # noqa: E402
from storm.record import record  # noqa: E402
from storm.thirty import choose, prepare  # noqa: E402


async def play(message):
    """One message, and what became of it."""
    try:
        case = await desk.handle(for_the_desk(message))
    except Exception as error:  # version 1 lets every failure through
        return {"message": message, "solved": False, "failed": type(error).__name__}
    calls = case["calls"]
    for call in calls[:-1]:
        call.pop("request")  # the last request holds the whole talk
    return {
        "message": message,
        "solved": outcomes.solved(message, case["answer"]),
        "source": outcomes.with_source(message, case["answer"]),
        "answer": case["answer"], "calls": calls, "cents": casebook.cents(case),
        "seconds": case["seconds"],
    }


async def play_all():
    casebook.saving = False
    database.use(database.copy())
    chosen = choose(messages())
    prepare(chosen)
    first = await play(chosen[0])  # alone: it fills the cache for all the others
    return [first, *await asyncio.gather(*(play(one) for one in chosen[1:]))]


def main():
    if asked.yes:
        played = {"day": str(date.today()), "cases": asyncio.run(play_all())}
        write("saved", asked.name, played)
    elif not asked.saved:
        raise SystemExit("This costs about $2 with version 1, 35 cents with version 2. "
                         "Start it with --yes, or see the last run with --saved.")
    saved = read("saved", asked.name)
    found = totals.numbers(saved["cases"])
    write("runs", f"{asked.name} sample", {"day": saved["day"]} | found)
    write("replies", asked.name, record(saved["cases"]))
    name = f"saved run, {asked.name}" if asked.saved else asked.name
    totals.show(name, saved["day"], found)


if __name__ == "__main__":
    main()
