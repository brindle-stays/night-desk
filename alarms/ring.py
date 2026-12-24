"""When would each alarm have rung in this month? python alarms/ring.py [2027-03-10]

Prometheus answers it: we ask for each rule minute by minute, for all thirty nights.
Before that it reads rules.yml again, so a change in the file counts at once.
"""
import json
import sys
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import urlopen

PROGRAM = "http://localhost:9090"
ADDRESS = f"{PROGRAM}/api/v1"
START = datetime(2027, 2, 13, 22, tzinfo=timezone.utc)
TOGETHER = timedelta(minutes=30)  # two rings that are closer than this are one


def read_rules_again():
    try:
        urlopen(f"{PROGRAM}/-/reload", data=b"").close()
    except HTTPError as error:
        raise SystemExit(f"rules.yml has a mistake:\n{error.read().decode()}") from None


def ask(what, **values):
    with urlopen(f"{ADDRESS}/{what}?{urlencode(values)}") as answer:
        return json.load(answer)["data"]


def minutes_of(rule, nights):
    """All minutes in which this rule was true. One question for each night."""
    found = []
    for start in nights:
        data = ask("query_range", query=rule, step=60, start=start.timestamp(),
                   end=(start + timedelta(hours=9)).timestamp())
        for series in data["result"]:
            found += [datetime.fromtimestamp(at, timezone.utc)
                      for at, _ in series["values"]]
    return found


def rings(minutes):
    """Neighbors belong together: from when until when did it ring?"""
    groups = []
    for minute in minutes:
        if groups and minute - groups[-1][1] <= TOGETHER:
            groups[-1][1] = minute
        else:
            groups.append([minute, minute])
    return groups


def times(found):
    return "1 time" if len(found) == 1 else f"{len(found)} times"


def main():
    nights = [START + timedelta(days=night) for night in range(30)]
    if len(sys.argv) > 1:
        nights = [datetime.fromisoformat(f"{sys.argv[1]}T22:00:00+00:00")]
    read_rules_again()
    for group in ask("rules")["groups"]:
        for rule in group["rules"]:
            found = rings(minutes_of(rule["query"], nights))
            print(f"{rule['name']:<13} {rule['labels']['who']:<15} {times(found)}")
            for start, end in found[-2:]:
                print(f"    {start:%B %d, %H:%M} to {end:%B %d, %H:%M}")


if __name__ == "__main__":
    main()
