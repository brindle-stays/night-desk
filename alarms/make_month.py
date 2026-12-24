"""Make the month of numbers and load it into Prometheus: python alarms/make_month.py

Everything in it is made up, with a fixed seed. `month.json` says what happens when.
"""
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))

from load import DATA, load  # noqa: E402
from one_month import MONTH, samples  # noqa: E402


def total(seconds, counts):
    """The end of the month, for promise.py."""
    results = {key[2]: value for key, value in counts.items()
               if key[0] == "desk_answers_total"}
    last = datetime.fromtimestamp(seconds, timezone.utc)
    return {"from": MONTH["first_night"], "to": f"{last:%Y-%m-%d}", "results": results}


def main():
    rows = list(samples())
    shutil.rmtree(DATA, ignore_errors=True)
    load(rows)
    month = total(*rows[-1])
    text = json.dumps(month, indent=1)
    (HERE / "month_totals.json").write_text(text, encoding="utf-8")
    print(f"made-up month: {sum(month['results'].values()):,} answers")


if __name__ == "__main__":
    main()
