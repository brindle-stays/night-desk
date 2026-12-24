"""Workflow or agent? A month of the season, kind by kind: python month.py

--two-runs compares two runs of the same thirty real cases on the same version.
"""
import argparse
import json
from textwrap import shorten

import settings

FOLDER = settings.FOLDER


def one_month():
    """The numbers are made up from what real runs took. See make_month.py."""
    text = (FOLDER / "data" / "last_month.jsonl").read_text(encoding="utf-8")
    kinds = {}
    for line in text.splitlines():
        case = json.loads(line)
        kinds.setdefault(case["kind"], []).append(case)
    print(f"{'kind':<25}{'cases':>6}{'steps a message':>18}{'solved':>9}"
          f"{'cents a solved case':>22}")
    for kind, cases in sorted(kinds.items(), key=lambda pair: -len(pair[1])):
        show(kind, cases)
    show("all", [case for cases in kinds.values() for case in cases])


def show(kind, cases):
    """Failed cases cost money too: all the cents, divided by the solved ones."""
    steps = [count for case in cases for count in case["steps"]]
    solved = sum(case["solved"] for case in cases)
    low, high = min(steps), max(steps)
    spread = f"{low}" if low == high else f"{low} to {high}"
    print(f"{kind:<25}{len(cases):>6,}{spread:>18}{solved / len(cases):>9.0%}"
          f"{sum(case['cents'] for case in cases) / solved:>22.1f}")


def two_runs():
    """Nothing was changed between them. So this much is noise."""
    runs = []
    for name in ("v3", "v3-again"):
        text = (FOLDER / "storm" / "saved" / f"{name}.json").read_text(encoding="utf-8")
        cases = json.loads(text)["cases"]
        runs.append({case["message"]["id"]: case for case in cases})
        print(f"run {len(runs)}: solved {sum(case['solved'] for case in cases)} of "
              f"{len(cases)}, {sum(len(case['calls']) for case in cases)} steps, "
              f"{sum(case['cents'] for case in cases):.1f} cents")
    first, second = runs
    other = [one for one in first if first[one]["solved"] != second[one]["solved"]]
    steps = [one for one in first
             if len(first[one]["calls"]) != len(second[one]["calls"])]
    print(f"another number of steps: {len(steps)} cases, another end: {len(other)}")
    for one in other:
        print(f"\n{first[one]['message']['text']}")
        for run in runs:
            print(f"-> {shorten(run[one]['answer'], 84, placeholder=' ...')}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--two-runs", action="store_true")
    two_runs() if parser.parse_args().two_runs else one_month()
