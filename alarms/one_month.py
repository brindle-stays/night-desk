"""The made-up month, minute by minute: messages, their results and their cost."""
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

import database

MONTH = json.loads((Path(__file__).parent / "month.json").read_text(encoding="utf-8"))
RETRIED = 0.004  # calls that fail once, on any night
CENTS = 1.1      # what one message costs, measured on real cases
OWNERS = """SELECT o.name, count(*) / 2400.0 AS share FROM owners o
            JOIN homes h ON h.owner = o.id GROUP BY o.id ORDER BY share DESC, o.name"""


def moment(text):
    return datetime.strptime(text, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)


def minutes():
    """Every minute in which the desk is open: 22:00 to 07:00, thirty times."""
    first = moment(f"{MONTH['first_night']} 22:00")
    for night in range(MONTH["nights"]):
        for minute in range(9 * 60 + 1):
            yield first + timedelta(days=night, minutes=minute)


def happening(now):
    return [one for one in MONTH["events"]
            if moment(one["from"]) <= now < moment(one["to"])]


def owners():
    """The seven largest by name, and everybody else together."""
    rows = [(row["name"], row["share"]) for row in database.rows(OWNERS)]
    named = [row for row in rows if row[0] == "Penrose Retreats"] + rows[:6]
    return named + [("all others", 1 - sum(share for _, share in named))]


def one_message(dice, count, events):
    """What becomes of one message: its result, its calls and its cost."""
    bad = dict(MONTH["bad_share"])
    for event in events:
        for kind, share in event.get("bad", {}).items():
            bad[kind] += share
    luck, result = dice.random(), "good"
    for kind, share in bad.items():
        if 0 <= luck < share:
            result = kind
        luck -= share
    count["desk_answers_total", "result", result] += 1
    count["desk_calls_total", "status", "200"] += 4
    failed = max([RETRIED, *(one.get("failed_calls", 0) for one in events)])
    while dice.random() < failed:
        count["desk_calls_total", "status", "529"] += 1


def money(dice, count, shares, events, messages):
    for owner, share in shares:
        times = max([1, *(one["times_the_cost"] for one in events
                          if one.get("owner") == owner)])
        cents = messages * share * CENTS * times * (0.8 + 0.4 * dice.random())
        count["desk_cents_total", "owner", owner] += cents


def samples():
    """The state of every counter, minute by minute."""
    dice, shares = random.Random(513), owners()
    count = {("desk_answers_total", "result", kind): 0
             for kind in ("good", *MONTH["bad_share"])}
    count |= {("desk_calls_total", "status", kind): 0 for kind in ("200", "529")}
    count |= {("desk_cents_total", "owner", owner): 0 for owner, _ in shares}
    for now in minutes():
        yield int(now.timestamp()), dict(count)
        events = happening(now)
        mean = MONTH["messages_an_hour"].get(str(now.hour), 0) / 60
        messages = sum(dice.random() < mean / 6 for _ in range(6))
        for _ in range(messages):
            one_message(dice, count, events)
        money(dice, count, shares, events, messages)
