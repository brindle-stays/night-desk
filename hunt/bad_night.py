"""The night of 19 March, made up: 900 cases, and from 00:20 on something is wrong.

Homes, owners and guests are the ones of our data. A new release at 00:20 changed one
number of the desk. Which one? That is the hunt.
"""
import random
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE.parent / name) for name in ("", "traces", "alarms")]

import database  # noqa: E402
from one_night import locks, pick  # noqa: E402

NIGHT = datetime(2027, 3, 19, 22, tzinfo=timezone.utc).timestamp()
CASES = 900
RELEASE = 140 * 60  # 00:20, in seconds after 22:00
BASE, HIT = 0.006, 0.85
KINDS = {"needs another home": 0.34, "door code": 0.24, "status question": 0.18,
         "heating or power": 0.14, "late arrival": 0.10}  # a cold night
SHAPES = {"needs another home": (19, 12.0, 49_000)}  # steps, seconds, tokens
USUAL = (6, 5.0, 21_500)
WHERE = ("model call", "find_home", "read_manual", "send_door_code")
BOOKINGS = """SELECT b.id AS booking, h.id AS home, h.town, h.road, o.name AS owner
              FROM bookings b JOIN homes h ON h.id = b.home
              JOIN owners o ON o.id = h.owner ORDER BY b.id"""


def when(dice):
    """Most guests write before two o'clock."""
    return int(9 * 3_600 * dice.random() ** 1.7)


def cases():
    """The same fields as in traces/night.db, and the release that answered."""
    dice, lock_of = random.Random(1903), locks()
    bookings = database.rows(BOOKINGS)
    for number, at in enumerate(sorted(when(dice) for _ in range(CASES)), start=1):
        home = bookings[int(dice.random() * len(bookings))]
        kind = pick(dice, KINDS)
        steps, seconds, tokens = SHAPES.get(kind, USUAL)
        luck, failed = dice.random(), None
        if luck < BASE:
            failed = WHERE[int(dice.random() * len(WHERE))]
        elif kind == "needs another home" and at >= RELEASE and luck < HIT:
            failed, steps = "move_guest", 24
        yield {
            "trace": f"{dice.getrandbits(128):032x}", "number": number, "at": at,
            "kind": kind, "booking": home["booking"], "owner": home["owner"],
            "town": home["town"], "road": home["road"], "lock": lock_of[home["home"]],
            "steps": steps, "seconds": round(seconds * (0.7 + 0.8 * dice.random()), 1),
            "tokens": int(tokens * (0.9 + 0.2 * dice.random())),
            "ok": int(failed is None), "failed_step": failed}
