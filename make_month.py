"""Make data/last_month.jsonl: a month of the season, 6,000 made-up cases as numbers.

How often each kind comes is our assumption (making/month.json). What a message of this
kind takes is drawn from the 60 real runs in storm/saved. The seed is fixed.
"""
import json
import random

import settings

CASES = 6_000
RUNS = ("v3.json", "v3-again.json")
FILE = settings.FOLDER / "data" / "last_month.jsonl"


def measured():
    """For each kind of the storm: steps and cents of every real message."""
    found = {}
    for name in RUNS:
        text = (settings.FOLDER / "storm" / "saved" / name).read_text(encoding="utf-8")
        for case in json.loads(text)["cases"]:
            one = (len(case["calls"]), case["cents"])
            found.setdefault(case["message"]["kind"], []).append(one)
    return found


def main():
    plan = json.loads((settings.FOLDER / "making" / "month.json").read_text("utf-8"))
    real, dice = measured(), random.Random(2027)
    kinds, sizes = plan["kinds"], plan["messages_in_a_case"]
    shares = [kind["share"] for kind in kinds.values()]
    with open(FILE, "w", encoding="utf-8") as file:
        for number in range(CASES):
            kind = dice.choices(list(kinds), shares)[0]
            runs = [run for like in kinds[kind]["like"] for run in real[like]]
            messages = int(dice.choices(list(sizes), list(sizes.values()))[0])
            drawn = dice.choices(runs, k=messages)
            file.write(json.dumps({
                "case": number + 1, "day": dice.randint(1, 30), "kind": kind,
                "steps": [steps for steps, _ in drawn],
                "cents": round(sum(cents for _, cents in drawn), 3),
                "solved": dice.random() < kinds[kind]["solved"]}) + "\n")
    print(f"{FILE.name}: {CASES:,} cases")


if __name__ == "__main__":
    main()
