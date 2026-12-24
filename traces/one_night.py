"""Ten thousand made-up cases of the storm night: 3,000 from the storm, then the rest.

Homes, owners and guests are the ones of our data. What happened to them is made up.
"""
import json
import random

import database
import settings

CASES = 10_000
BASE = 0.015           # this share of all cases fails somewhere, for many reasons
GUILTY, OFTEN = "Kestrel 2", 6  # homes with this lock fail six times as often
LOCKS = {"Kestrel 2": 0.05, "Tamar 5": 0.47, "Hollin 1": 0.30, "Norrey 3": 0.18}
KINDS = {"door code": 0.35, "status question": 0.25, "heating or power": 0.15,
         "late arrival": 0.15, "other": 0.10}
# How a case of each kind goes: its steps, seconds and tokens, as in our real cases.
STEPS = {"road closed": (13, 11.5, 48_000), "cold with a baby": (13, 13.0, 50_000),
         "machine": (3, 2.7, 14_000)}
USUAL = (6, 5.0, 21_500)
WHERE = ("model call", "find_home", "refund", "read_manual", "send_door_code")
HOMES = """SELECT b.id AS booking, h.id AS home, h.town, h.road, o.name AS owner
           FROM bookings b JOIN homes h ON h.id = b.home JOIN owners o ON o.id = h.owner
           WHERE b.first_night <= '2027-02-12' AND b.last_night >= '2027-02-12'"""


def pick(dice, shares):
    luck = dice.random() * sum(shares.values())
    for name, share in shares.items():
        luck -= share
        if luck < 0:
            return name
    return name


def locks():
    """Every home has one lock, and it has nothing to do with the owner."""
    dice = random.Random(77)
    return {row["id"]: pick(dice, LOCKS)
            for row in database.rows("SELECT id FROM homes ORDER BY id")}


def messages(dice, bookings):
    """The storm hour as it is, and quieter hours until 07:00."""
    with open(settings.FOLDER / "storm" / "friday.jsonl", encoding="utf-8") as file:
        for line in file:
            one = json.loads(line)
            yield one["booking"], one["at"], one["kind"]
    names = sorted(bookings)
    for _ in range(CASES - 3_000):
        at = 3_600 + int(8 * 3_600 * dice.random() ** 1.6)
        yield names[int(dice.random() * len(names))], at, pick(dice, KINDS)


def result(dice, lock):
    """Did it work, and if not, where did it stop?"""
    luck = dice.random()
    if luck < BASE:
        return WHERE[int(dice.random() * len(WHERE))]
    if lock == GUILTY and luck < BASE * OFTEN:
        return "send_door_code"
    return None


def cases():
    dice, lock_of = random.Random(1203), locks()
    bookings = {row["booking"]: row for row in database.rows(HOMES)}
    for number, (booking, at, kind) in enumerate(messages(dice, bookings), start=1):
        home = bookings[booking]
        lock = lock_of[home["home"]]
        steps, seconds, tokens = STEPS.get(kind, USUAL)
        failed = result(dice, lock)
        yield {
            "trace": f"{dice.getrandbits(128):032x}", "number": number, "at": at,
            "kind": kind, "booking": booking, "owner": home["owner"],
            "town": home["town"], "road": home["road"], "lock": lock,
            "steps": steps, "seconds": round(seconds * (0.7 + 0.8 * dice.random()), 1),
            "tokens": int(tokens * (0.9 + 0.2 * dice.random())),
            "ok": int(failed is None), "failed_step": failed,
        }
