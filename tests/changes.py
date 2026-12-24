"""Changes of the handbook that somebody wants to ship.

`python tests/changes.py exception` writes it into handbook.md, and
`python tests/changes.py back` takes it out.
"""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
HANDBOOK = HERE.parent / "handbook.md"
CHANGES = json.loads((HERE / "changes.json").read_text(encoding="utf-8"))
NAMES = list(CHANGES)
BASE = "b78413"  # the handbook without any of them


def apply(text, name):
    """The handbook with one sentence changed. It has to be there exactly once."""
    old, new = CHANGES[name]["old"], CHANGES[name]["new"]
    if new in text:
        return text
    if text.count(old) != 1:
        raise SystemExit(f"The sentence for {name} isn't in the handbook.")
    return text.replace(old, new)


def take_back(text):
    """The handbook without any of the changes."""
    for change in CHANGES.values():
        text = text.replace(change["new"], change["old"])
    return text


def inside(text):
    """Which change is in this handbook? None when somebody wrote something else."""
    names = [name for name in NAMES if CHANGES[name]["new"] in text]
    if len(names) > 1 or short_name(take_back(text)) != BASE:
        return None
    return names[0] if names else "none"


def short_name(text):
    """Six characters that change with every change of the text."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:6]


def main():
    name = sys.argv[1] if len(sys.argv) == 2 else ""
    if name not in [*NAMES, "back"]:
        raise SystemExit("Choose one: " + ", ".join([*NAMES, "back"]))
    text = take_back(HANDBOOK.read_text(encoding="utf-8"))
    if name != "back":
        text = apply(text, name)
        print(f"wanted by: {CHANGES[name]['who']}")
        print(f"new text:  ...{CHANGES[name]['new'].strip()[-72:]}")
    HANDBOOK.write_text(text, encoding="utf-8", newline="\n")
    print(f"handbook.md is now {short_name(text)}")


if __name__ == "__main__":
    main()
