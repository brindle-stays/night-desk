"""Count the log of the storm hour by any field: python count_log.py owner --failed

--step NAME   only this step, such as move_guest
--failed      only the steps that did not work
"""
import argparse
import json
from collections import Counter

import programs


def events():
    with open(programs.LOGS / "fields.jsonl", encoding="utf-8") as file:
        return [json.loads(line) for line in file]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("field", choices=["step", "owner", "booking", "case", "ok"])
    parser.add_argument("--step")
    parser.add_argument("--failed", action="store_true")
    asked = parser.parse_args()
    chosen = [one for one in events()
              if asked.step in (None, one["step"]) and not (asked.failed and one["ok"])]
    counted = Counter(one[asked.field] for one in chosen)
    print(f"{len(chosen):,} lines, {len(counted):,} different values of {asked.field}")
    for value, count in counted.most_common(8):
        print(f"{count:>6,}  {value}")


if __name__ == "__main__":
    main()
