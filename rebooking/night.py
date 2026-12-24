"""The storm night in a copy of the data: every run begins with the same facts."""
import json
import os
import shutil
import sqlite3
from pathlib import Path

import bookings
import database
import homes
import settings

NIGHT = "2027-02-12"
NORA = "BR-4471"
HERE = settings.FOLDER / "rebooking"
RUN = Path(os.environ.get("NIGHT_RUN", HERE / "run"))  # what a run leaves behind
FILE = RUN / "night.db"


def fresh():
    """Begin the night again. The real data stays as it is."""
    RUN.mkdir(parents=True, exist_ok=True)
    for old in RUN.glob("*.*"):  # the kept evening (evening.py) is a folder
        old.unlink()
    shutil.copy(database.FILE, FILE)
    go_on()


def go_on():
    """The same night, as the last run left it."""
    if not FILE.exists():
        raise SystemExit("There is no night to go on with. Start one first.")
    database.use(sqlite3.connect(FILE, isolation_level=None))
    settings.TODAY = NIGHT


def in_memory():
    """For runs that only look: nothing is kept."""
    database.use(database.copy())
    settings.TODAY = NIGHT


def free_homes():
    """Everything about the 721 homes that are free tonight, manuals included."""
    free = database.rows(homes.FREE, NIGHT, NIGHT, NIGHT)
    return [homes.by_name(home["name"]) for home in free]


def storm(counts):
    """The first messages of each kind from the recorded storm."""
    text = (settings.FOLDER / "storm" / "friday.jsonl").read_text(encoding="utf-8")
    messages = [json.loads(line) for line in text.splitlines()]
    return [one for kind, count in counts.items()
            for one in [one for one in messages if one["kind"] == kind][:count]]


def show(booking=NORA):
    """What really happened to this family. The database says it, not the agent."""
    card = bookings.card(booking)
    paid = [one["dollars"] for one in card["refunds"]]
    code = "yes" if card["code_sent"] else "no"
    print(f"in the database  home: {card['home']}, moved from: {card['moved_from']}")
    print(f"{'':17}refunds: {len(paid)}, together ${sum(paid)}")
    print(f"{'':17}door code in the app: {code}")
