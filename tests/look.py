"""One kept try of one case: python tests/look.py S-04   (add: did, or 2 for try 2)

First what the guest wrote and what the desk answered. With "did" also what the desk
did, what is true afterwards, and which checks failed. It never asks Claude.
"""
import json
import sys
import textwrap
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from tests import report  # noqa: E402

RUNS = ("today", "baseline")  # the newest one that has this case


def find(name, number):
    for run in RUNS:
        result = report.load(run)
        for one in result["tries"] if result else []:
            if (one["case"], one["try"]) == (name, number):
                return result["day"], one
    raise SystemExit(f"There is no kept try {number} of {name}")


def words(who, text):
    print(textwrap.fill(text, 86, initial_indent=f"{who:<7}",
                        subsequent_indent=" " * 7))


def did(one):
    """The tools it used, and the world after it."""
    world = one["world"]
    paid = ", ".join(f"${dollars}" for dollars in world["paid"]) or "nothing"
    words("Used:", ", ".join(dict.fromkeys(step["tool"] for step in one["steps"])))
    print(f"True:  sleeps at {world['home']['name']}")
    print(f"       code sent to the app: {'yes' if world['code_sent'] else 'no'}")
    print(f"       paid: {paid}, mails: {len(world['mails'])}")
    print(f"Failed: {', '.join(one['failed']) or 'no check'}")


def main():
    name, *more = sys.argv[1:] or ["S-04"]
    number = next((int(word) for word in more if word.isdigit()), 1)
    day, one = find(name, number)
    cases = {case["id"]: case for case in json.loads(report.CASES.read_text("utf-8"))}
    print(f"{name}, try {number}, kept on {day}")
    words("Guest:", cases[name]["text"])
    words("Desk:", one["answer"])
    if "did" in more:
        did(one)


if __name__ == "__main__":
    main()
