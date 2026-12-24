"""Two kept runs side by side: python tests/compare.py baseline warmer

`--rounds 2` stops after two rounds, `--only N-04,N-08` looks at some cases.
It costs nothing.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from tests import gate, report  # noqa: E402

parser = argparse.ArgumentParser()
parser.add_argument("before")
parser.add_argument("after")
parser.add_argument("--rounds", type=int, help="only the first rounds, no verdict")
parser.add_argument("--only", help="some cases, such as N-04,N-08")


def keep(result, only):
    """The same run with fewer cases. What it says is then said of these only."""
    tries = [one for one in result["tries"] if one["case"] in only]
    return result | {"tries": tries, "aimed": True}


def show_rounds(before, after, last=None):
    pairs = list(zip(report.rounds(before), report.rounds(after)))
    for number, (old, new) in enumerate(pairs[:last], start=1):
        print(f"round {number:<16} {old:>8} {new:>10}   {new - old:+}")


def show_all(before, after):
    old, new = before["tries"], after["tries"]
    good = [sum(report.rounds(one)) for one in (before, after)]
    print(f"all tries              {good[0]:>4} of {len(old)}  "
          f"{good[1]:>4} of {len(new)}")
    (low, high), (from_, to) = report.truth(before), report.truth(after)
    print(f"the truth, from to  {low:>5}-{high} %  {from_:>5}-{to} %")
    apart = from_ > high or to < low
    print("the two ranges "
          + ("lie apart" if apart else "overlap: no difference to see"))


def show_cases(before, after):
    old, new = gate.by_case(before), gate.by_case(after)
    change = {name: gate.share(new[name]) - gate.share(old[name]) for name in new}
    better = [name for name in change if change[name] > 0]
    worse = [name for name in change if change[name] < 0]
    print(f"better: {', '.join(better) or 'none'}")
    print(f"worse:  {', '.join(worse) or 'none'}")


def main():
    asked = parser.parse_args()
    before, after = report.load(asked.before), report.load(asked.after)
    only = asked.only.split(",") if asked.only else None
    if after["aimed"] and not only:  # it speaks of its own cases only
        only = sorted({one["case"] for one in after["tries"]})
    if only:
        before, after = keep(before, only), keep(after, only)
    print(f"cases right           {asked.before:>8} {asked.after:>10}")
    if before["times"] == after["times"]:
        show_rounds(before, after, asked.rounds)
    if asked.rounds:
        return
    show_all(before, after)
    show_cases(before, after)


if __name__ == "__main__":
    main()
