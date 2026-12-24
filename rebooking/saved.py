"""Runs on real Claude cost money: keep the results, and show them again for free."""
import asyncio
import json
from dataclasses import asdict
from datetime import date

import settings

FOLDER = settings.FOLDER / "rebooking" / "saved"


def command_line(parser, times=1):
    """What all these scripts have in common."""
    parser.add_argument("--times", type=int, default=times, help="runs of each kind")
    parser.add_argument("--saved", action="store_true", help="show the last runs again")
    parser.add_argument("--add", action="store_true", help="keep the runs before, too")
    return parser.parse_args()


def plain(result):
    """A run as numbers and words, ready for a file."""
    return {name: value for name, value in asdict(result).items() if name != "waiting"}


async def rows(name, asked, kinds):
    """Run every kind `times` times, all at once, or read the last runs."""
    file = FOLDER / f"{name}.json"
    kept = json.loads(file.read_text(encoding="utf-8")) if file.exists() else {}
    if asked.saved:
        print(f"saved runs of {kept['day']}, {kept['model']}\n")
        return kept["rows"]
    print(f"real Claude, {settings.MODEL}\n")
    runs = [kind() for kind in kinds for _ in range(asked.times)]
    found = await asyncio.gather(*runs)
    write(name, (kept["rows"] if asked.add else []) + found)
    return found


def write(name, found):
    FOLDER.mkdir(exist_ok=True)
    kept = {"day": str(date.today()), "model": settings.MODEL, "rows": found}
    text = json.dumps(kept, indent=1, default=str)
    (FOLDER / f"{name}.json").write_text(text, encoding="utf-8")
