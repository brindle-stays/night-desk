"""Which version of the Night Desk is played: this one, or another folder."""
import argparse
import ast
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent


def command_line(**more):
    """--project ../v1 plays another version, --set CACHE=False changes a setting."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", default=HERE.parent, type=Path)
    parser.add_argument("--set", action="append", default=[], metavar="NAME=VALUE")
    for name, text in more.items():
        if isinstance(text, int):
            parser.add_argument(f"--{name}", type=int, default=text)
        elif isinstance(text, tuple):
            parser.add_argument(f"--{name}", choices=text, default=text[0])
        else:
            parser.add_argument(f"--{name}", action="store_true", help=text)
    asked = parser.parse_args()
    sys.path[:0] = [str(asked.project.resolve()), str(HERE.parent)]
    asked.name = _change_settings(asked.set)
    if "tier" in more and asked.tier != more["tier"][0]:
        asked.name += f" {asked.tier}"
    return asked


def _change_settings(changes):
    """Returns the name of this run: "v2", or "v2 CACHE=False"."""
    import settings
    for change in changes:
        name, _, value = change.partition("=")
        if not hasattr(settings, name):
            raise SystemExit(f"There is no setting called {name}.")
        try:
            value = ast.literal_eval(value)
        except (SyntaxError, ValueError):
            pass  # a plain word, such as the name of a model
        setattr(settings, name, value)
    settings.TODAY = "2027-02-12"
    return " ".join([settings.VERSION, *changes])


def messages():
    """The storm, message by message."""
    with open(HERE / "friday.jsonl", encoding="utf-8") as file:
        return [json.loads(line) for line in file]


def for_the_desk(message):
    """Without our own notes: the desk has to find out by itself."""
    return {name: message[name] for name in message if name not in ("kind", "again")}


def write(folder, name, content):
    file = HERE / folder / f"{name.replace(' ', '-')}.json"
    file.parent.mkdir(exist_ok=True)
    text = json.dumps(content, indent=1, default=lambda block: block.to_dict())
    file.write_text(text, encoding="utf-8")


def read(folder, name):
    file = HERE / folder / f"{name.replace(' ', '-')}.json"
    if not file.exists():
        raise SystemExit(f"{folder}/{file.name} isn't there yet.")
    return json.loads(file.read_text(encoding="utf-8"))
