"""What happened in these nights? python alarms/nights.py 2027-03-03 2027-03-10

Failed calls and bad answers side by side, and how often the old alarm rang.
"""
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

from ring import ask, minutes_of, read_rules_again, rings, times

MONTH = json.loads((Path(__file__).parent / "month.json").read_text(encoding="utf-8"))
CALLS = 'sum(last_over_time(desk_calls_total{status!="200"}[30m]))'
ANSWERS = 'sum(last_over_time(desk_answers_total{result!="good"}[30m]))'


def counted(what, start):
    """A counter only grows: its end minus its start is this one night."""
    at = (start.timestamp(), (start + timedelta(hours=9)).timestamp())
    first, last = (float(ask("query", query=what, time=moment)["result"][0]["value"][1])
                   for moment in at)
    return round(last - first)


def old_alarm():
    return next(rule["query"] for group in ask("rules")["groups"]
                for rule in group["rules"] if rule["name"] == "OldErrorRate")


def main():
    read_rules_again()
    for day in sys.argv[1:]:
        start = datetime.fromisoformat(f"{day}T22:00:00+00:00")
        what = [one["what"] for one in MONTH["events"] if one["from"].startswith(day)]
        rang = rings(minutes_of(old_alarm(), [start]))
        print(f"{start:%B %d}: {', '.join(what) or 'an ordinary night'}")
        print(f"    failed calls {counted(CALLS, start)}, "
              f"bad answers {counted(ANSWERS, start)}, "
              f"the old alarm rang {times(rang)}")


if __name__ == "__main__":
    main()
