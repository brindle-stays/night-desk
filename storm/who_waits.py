"""Who waits in the line, and how long? python storm/who_waits.py [--seconds 12]

The storm again, on an evening with slow answers. The desk's own code decides who
comes next. Claude is a stand-in, so it is free. The overload of 22:17 is left out.
"""
import argparse
import gc
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).parent.parent)]

import clock  # noqa: E402  (the path has to be set first)
import desk  # noqa: E402
import fast_time  # noqa: E402
import settings  # noqa: E402
from project import messages  # noqa: E402
from storm import claude_tonight, night  # noqa: E402

USUAL = 7       # seconds for one message, from capacity.py
TOO_LATE = 120  # seconds, our promise
BIG = "Longshore Homes"
GROUPS = {("guest", True): f"guests of {BIG}",
          ("guest", False): "guests of all other owners",
          ("machine", True): "Longshore's own system"}
ONES = {"Nora, 22:08": "M-1147", "Ruth Keller's guest, 22:08": "M-1156"}
waited, sent_away = {}, []


def with_a_stopwatch(turn):
    """The line stays as it is. We only note how long each message stood in it."""
    async def timed(message):
        came = clock.now()
        if let_in := await turn(message):
            waited[message["id"]] = clock.now() - came
        return let_in
    return timed


def that_comes_again(handle):
    """Longshore's system does what a 429 says: it waits, and asks once more."""
    async def ask(message):
        case = await handle(message)
        while case.get("retry_after") and message["sender"] == "machine":
            sent_away.append(message["id"])
            await clock.pause(case["retry_after"])
            case = await handle(message)
        return case
    return ask


def show(storm):
    print("seconds in the line            average   longest   over two minutes")
    for group, name in GROUPS.items():
        times = [waited[m["id"]] for m in storm if m["id"] in waited
                 and (m["sender"], m["owner"] == BIG) == group]
        average, late = sum(times) / len(times), sum(one > TOO_LATE for one in times)
        print(f"{name:<30} {average:>7.0f} {max(times):>9.0f} {late:>18}")
    for name, one in ONES.items():
        print(f"{name:<30} {f'{waited[one]:.0f}' if one in waited else 'sent away':>7}")
    people = sum(m["sender"] == "guest" and m["id"] not in waited for m in storm)
    print(f"sent away at once: {people} guests, "
          f"{len(set(sent_away))} automatic questions")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=12, help="for one message")
    seconds = parser.parse_args().seconds
    settings.TODAY = "2027-02-12"
    claude_tonight.SLOWER, claude_tonight.OVERLOAD = seconds / USUAL, (0, 0, 0)
    desk.line.turn = with_a_stopwatch(desk.line.turn)
    desk.handle = that_comes_again(desk.handle)
    gc.disable()  # an hour fits into the memory, and tidying up takes seconds
    storm = messages()
    fast_time.run(night.night(storm, night.set_the_scene(storm, "start")))
    print(f"replay, {settings.AT_ONCE} places, {seconds:.0f} seconds for one message, "
          "Claude is a stand-in")
    show(storm)


if __name__ == "__main__":
    main()
