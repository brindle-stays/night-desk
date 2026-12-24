"""Write the three boards for Grafana as JSON: python alarms/make_boards.py"""
import json
from pathlib import Path

import panels
from questions import (ALARMS, ALL, BAD, COST, EARLIER, GOOD, LAST_HOUR, LAST_MINUTES,
                       in_a_month, so_far)

BOARDS = Path(__file__).parent / "grafana" / "boards"
WHOLE_MONTH = ("2027-02-13T22:00:00Z", "2027-03-15T07:00:00Z")
NIGHT = ("2027-03-10T22:00:00Z", "2027-03-11T02:00:00Z")
HUNT = ("2027-03-19T22:00:00Z", "2027-03-20T04:00:00Z")


def promise():
    return [
        panels.number("Answers that helped (promised: 99 %)", 0,
                      f"{so_far(GOOD)} / {so_far(ALL)}", unit="percentunit",
                      decimals=2),
        panels.number("Bad answers this month", 8, so_far(BAD), decimals=0),
        panels.number("Budget used", 16, f"{so_far(BAD)} / (0.01 * {so_far(ALL)})",
                      unit="percentunit", decimals=0),
        panels.line("How fast the budget burns (1: it lasts the month, 14.4: wake "
                    "Marcus)", (0, 3, 24, 6), [LAST_HOUR], 14.4),
        panels.on_off("Which alarm rings?", (0, 9, 24, 5), map(in_a_month, ALARMS))]


def night(day):
    return [
        panels.line(f"{day}: how fast the budget burns (14.4: wake Marcus)",
                    (0, 0, 24, 8), [LAST_HOUR, LAST_MINUTES], 14.4),
        panels.on_off("Which alarm rings?", (0, 8, 24, 6), ALARMS)]


def money():
    return [
        panels.bars("What 24 hours cost, all owners together", (0, 0, 24, 6),
                    f"sum({COST.format('')})", unit="currencyUSD"),
        panels.ranking("Last night against two weeks before (1: the same)",
                       (0, 6, 24, 8), f"topk(5, {COST.format('')} / ({EARLIER}))")]


def board(name, title, content, time):
    for place, one in enumerate(content, start=1):
        one["id"] = place
    page = {"uid": name, "title": title, "timezone": "utc", "panels": content,
            "time": dict(zip(("from", "to"), time)), "schemaVersion": 42, "version": 1}
    BOARDS.mkdir(parents=True, exist_ok=True)
    (BOARDS / f"{name}.json").write_text(json.dumps(page), encoding="utf-8")


if __name__ == "__main__":
    board("promise", "The promise to the guests", promise(), WHOLE_MONTH)
    board("night", "The night of 10 March", night("10 March"), NIGHT)
    board("hunt", "The night of 19 March", night("19 March"), HUNT)
    board("money", "The money", money(), WHOLE_MONTH)
