"""What a run of the test set says, in a few lines, and where it is kept."""
import json
import math
from pathlib import Path

from tests import always, gate

FOLDER = Path(__file__).parent / "results"
CASES = Path(__file__).parent / "cases.json"


def save(name, result):
    text = json.dumps(result, indent=1, ensure_ascii=False)
    (FOLDER / f"{name}.json").write_text(text, encoding="utf-8")


def load(name):
    """A kept run, or None. Today's checks look at it: a new check costs nothing."""
    file = FOLDER / f"{name}.json"
    if not file.exists():
        return None
    result = json.loads(file.read_text(encoding="utf-8"))
    cases = {case["id"]: case for case in json.loads(CASES.read_text(encoding="utf-8"))}
    for one in result["tries"]:
        one["failed"] = always.failed_checks(cases[one["case"]], one)
    return result


def rounds(result):
    """How many cases were right in the first try, in the second, in the third."""
    return [sum(not one["failed"] for one in result["tries"] if one["try"] == number)
            for number in range(1, result["times"] + 1)]


def guess(good, of):
    """Where the true share could be: the 95 % interval of Wilson, in percent."""
    share, z = good / of, 1.96
    middle = share + z * z / (2 * of)
    width = z * math.sqrt(share * (1 - share) / of + z * z / (4 * of * of))
    return [round(100 * (middle + side * width) / (1 + z * z / of)) for side in (-1, 1)]


def truth(result):
    """How far to trust the number: thirty cases, however often each was tried.

    A run aimed at a few cases speaks only of these, and there every try counts.
    """
    tries = len(result["tries"])
    of = tries if result["aimed"] else tries // result["times"]
    return guess(sum(rounds(result)) / tries * of, of)


def show(result, saved=False):
    cases, tries = gate.by_case(result), result["tries"]
    good, many = sum(rounds(result)), len(cases) > 1
    low, high = truth(result)
    print(("saved run of " + result["day"] + ": " if saved else "")
          + f"{len(cases)} case{'s' if many else ''}, {result['times']} tries each")
    print(f"{result['model']}, handbook {result['handbook']}")
    print(f"right: {good} of {len(tries)} tries, {good / len(tries):.0%}"
          + (f" (the truth: somewhere from {low} to {high} %)" if many else ""))
    weak = {name: bad for name, found in cases.items()
            if (bad := [one for one in found if one["failed"]])}
    if many:
        print(f"by round: {', '.join(map(str, rounds(result)))} of {len(cases)}")
        print(f"right every time: {len(cases) - len(weak)} of {len(cases)} cases")
    for name, bad in sorted(weak.items(), key=lambda pair: -len(pair[1]))[:4]:
        print(f"  {name}  {len(cases[name]) - len(bad)} of {len(cases[name])}  "
              f"failed: {', '.join(bad[0]['failed'])}")
    print(f"{sum(one['cents'] for one in tries):.0f} cents")
