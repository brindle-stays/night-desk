"""The three groups of the test set, in one kept run: python tests/groups.py baseline"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from tests import report  # noqa: E402


def main():
    result = report.load(sys.argv[1] if len(sys.argv) > 1 else "baseline")
    cases = json.loads(report.CASES.read_text(encoding="utf-8"))
    print(f"saved run of {result['day']}")
    for group in ("works", "safety", "not yet"):
        good = {case["id"]: sum(not one["failed"] for one in result["tries"]
                                if one["case"] == case["id"])
                for case in cases if case["group"] == group}
        every = [name for name, count in good.items() if count == result["times"]]
        print(f"{group:<8} {len(good):>2} cases, {len(every):>2} right every time")
        for name, count in good.items():
            if group == "not yet" or name not in every:
                print(f"  {name}  {count} of {result['times']}")


if __name__ == "__main__":
    main()
