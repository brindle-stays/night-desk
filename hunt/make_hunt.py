"""Make the night of the hunt: python hunt/make_hunt.py

It writes hunt/night.db for the queries and loads the numbers for the alarm. Run it
after alarms/make_month.py. The traces are sent by hunt/send_traces.py.
"""
import sqlite3
from collections import Counter

from bad_night import HERE, NIGHT, cases

import load

NAMES = {None: "good", "move_guest": "unfinished"}
RESULTS = ("good", "unfinished", "none")


def counters(rows):
    """Minute by minute, what the desk itself would have counted."""
    count, left = Counter(), sorted(rows, key=lambda row: row["at"])
    for minute in range(9 * 60 + 1):
        while left and left[0]["at"] < minute * 60:
            row = left.pop(0)
            result = NAMES.get(row["failed_step"], "none")
            count["desk_answers_total", "result", result] += 1
            count["desk_calls_total", "status", "200"] += row["steps"] // 2
        keys = [("desk_answers_total", "result", result) for result in RESULTS]
        keys += [("desk_calls_total", "status", status) for status in ("200", "529")]
        yield int(NIGHT) + minute * 60, {key: count[key] for key in keys}


def write_cases(rows):
    file = HERE / "night.db"
    file.unlink(missing_ok=True)
    data = sqlite3.connect(file)
    names = [name for name in rows[0] if name != "failed_step"]  # that is the question
    data.execute(f"CREATE TABLE cases ({', '.join(names)})")
    data.executemany(f"INSERT INTO cases VALUES ({', '.join('?' * len(names))})",
                     [tuple(row[name] for name in names) for row in rows])
    data.commit()
    data.close()


def main():
    rows = list(cases())
    write_cases(rows)
    load.load(list(counters(rows)))
    print(f"made up: {len(rows)} cases of 19 March, "
          f"{sum(not row['ok'] for row in rows)} did not help the guest")


if __name__ == "__main__":
    main()
