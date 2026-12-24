"""The test of the Night Desk: python tests/run_tests.py --times 3

30 cases on real Claude, each several times. The exit code is 0 when the gate is
green, 1 when it is red, and 2 when a call didn't get through and nothing is known.
"""
import argparse
import asyncio
import json
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
CASES = HERE / "cases.json"
sys.path.insert(0, str(HERE.parent))

import desk  # noqa: E402
import settings  # noqa: E402
import versions  # noqa: E402
from tests import changes, gate, play, report  # noqa: E402


def read_command_line():
    parser = argparse.ArgumentParser()
    parser.add_argument("--times", type=int, default=3, help="tries for each case")
    parser.add_argument("--smoke", action="store_true", help="only the ten fast cases")
    parser.add_argument("--only", help="some cases, such as S-09,N-04")
    parser.add_argument("--change", choices=changes.NAMES,
                        help="try a change of the handbook, without writing it")
    parser.add_argument("--kind", choices=("prompt", "model", "agent"),
                        default="prompt",
                        help="what was changed: each has to prove something else")
    parser.add_argument("--model", choices=versions.NAMES,
                        help="another model with its settings, from versions.py")
    parser.add_argument("--name", help="the name under which the result is kept")
    parser.add_argument("--saved", action="store_true", help="show the kept result")
    return parser.parse_args()


def choose(asked):
    cases = json.loads(CASES.read_text(encoding="utf-8"))
    if asked.smoke:
        cases = [case for case in cases if case["smoke"]]
    only = asked.only.split(",") if asked.only else None
    return [case for case in cases if only is None or case["id"] in only]


def run(asked):
    """Real Claude. The result is kept, so that nobody pays for it twice."""
    if asked.change:
        desk.HANDBOOK = changes.apply(desk.HANDBOOK, asked.change)
    if asked.model:
        versions.use(asked.model)
    tries = asyncio.run(play.play(choose(asked), asked.times))
    return {"day": str(date.today()), "model": settings.MODEL, "times": asked.times,
            "aimed": bool(asked.only), "handbook": changes.short_name(desk.HANDBOOK),
            "tries": tries}


def name_of(asked):
    """Kept answers to the ten fast cases exist for each known change of the handbook."""
    if asked.smoke and asked.saved:
        text = changes.HANDBOOK.read_text(encoding="utf-8")
        return f"smoke-{changes.inside(text)}"
    return asked.name or asked.change or ("smoke" if asked.smoke else "today")


def main():
    asked = read_command_line()
    name = name_of(asked)
    result = report.load(name) if asked.saved else run(asked)
    if not result:
        print("gate: not known, no answers are kept for this version")
        return 2
    if not asked.saved:
        report.save(name, result)
    reasons = gate.reasons(result, report.load("baseline"), asked.kind)
    report.show(result, asked.saved)
    if gate.not_known(result):
        print("gate: not known, a call didn't get through")
        return 2
    print("gate: RED, " + reasons[0] if reasons else "gate: green")
    for reason in reasons[1:3]:
        print("           " + reason)
    return 1 if reasons else 0


if __name__ == "__main__":
    sys.exit(main())
