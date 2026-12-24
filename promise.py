"""The promise to our guests as a number: python promise.py [--promised 99.5]

"A guest gets a usable answer within two minutes." The month is made up.
"""
import argparse
import json

import settings

PROMISED = 99.0       # of 100 answers
LONGEST = 120         # seconds
MONTH = settings.FOLDER / "alarms" / "month_totals.json"


def kept(answer):
    """Is this a good answer, one that keeps the promise?"""
    return (
        answer["status"] == 200
        and answer["stop"] == "end_turn"
        and answer["seconds"] <= LONGEST
        and not answer.get("unfinished")
    )


def budget(answers, promised):
    """How many bad answers the promise still allows."""
    return answers * (100 - promised) / 100


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--promised", type=float, default=PROMISED)
    promised = parser.parse_args().promised
    month = json.loads(MONTH.read_text(encoding="utf-8"))
    results = month["results"]
    answers, good = sum(results.values()), results["good"]
    allowed, bad = budget(answers, promised), answers - good
    print(f"made-up month, {month['from']} to {month['to']}: {answers:,} answers")
    print(f"promised   {promised:.1f} of 100 answers are good")
    print(f"measured   {good / answers:.2%}")
    print(f"budget     {allowed:,.0f} bad answers are allowed in this month")
    print(f"used       {bad:,} ({bad / allowed:.0%}): "
          + ", ".join(f"{count} {kind}" for kind, count in results.items()
                      if kind != "good"))
    left = allowed - bad
    print(f"left       {left:,.0f}" if left >= 0
          else f"broken     by {-left:,.0f} answers")


if __name__ == "__main__":
    main()
