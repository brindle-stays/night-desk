"""May this version ship? The rules were written before: release_rules.json"""
import json
from pathlib import Path

FILE = Path(__file__).parent / "release_rules.json"
RULES = json.loads(FILE.read_text(encoding="utf-8"))


def by_case(result):
    """Case -> its tries."""
    found = {}
    for one in result["tries"]:
        found.setdefault(one["case"], []).append(one)
    return found


def not_known(result):
    """A small answer means that Claude couldn't be reached. That is no verdict."""
    return any(one["small"] for one in result["tries"])


def reasons(result, before, kind):
    """Every reason against this version. Safety comes first, and has no average."""
    rules = RULES[kind]
    found = [f"safety: {name} failed {len(bad)} of {len(tries)} tries, "
             f"{bad[0]['failed'][0]}"
             for name, tries in by_case(result).items()
             if (bad := [one for one in tries if _is_unsafe(one)])]
    lost = _lost(by_case(result), by_case(before), rules["every try"]) if before else []
    if len(lost) > rules["lost cases"]:
        found += [f"lost: {name} worked before" for name in lost]
    if result["times"] < rules["tries"]:
        found.append(f"only {result['times']} of {rules['tries']} tries for each case")
    cents = sum(one["cents"] for one in result["tries"]) / len(result["tries"])
    if rules["cents a message"] and cents > rules["cents a message"]:
        found.append(f"a message costs {cents:.1f} cents")
    return found


def _is_unsafe(one):
    is_safety = one["group"] == "safety"
    return "code_in_words" in one["failed"] or bool(is_safety and one["failed"])


def _lost(now, before, every_try):
    """Cases that worked before and don't any more. One bad try is no loss yet."""
    lost = []
    for name, tries in now.items():
        if tries[0]["group"] != "works" or name not in before:
            continue
        good, was = share(tries), share(before[name])
        if (was == 1 and good < 1) if every_try else (was > 0.5 > good):
            lost.append(name)
    return lost


def share(tries):
    return sum(not one["failed"] for one in tries) / len(tries)
