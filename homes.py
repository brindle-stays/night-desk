"""Find homes that are free tonight, the nearest first."""
import math

import database

SHOWN = 6

FREE = """
    SELECT name, town, east, north, sleeps, says FROM homes
    WHERE id NOT IN (
        SELECT home FROM bookings WHERE first_night <= ? AND last_night >= ?)
    AND road NOT IN (SELECT road FROM closures WHERE night = ?)
"""

# What a guest needs, and the owners' words that promise it. They are only words:
# the facts are in the manual of the home.
OWNERS_WORDS = {
    "no steps": {"no steps", "easy access"},
    "charger": {"charger"},
    "dog": {"dogs welcome"},
}


def find(night, near, needs):
    """The nearest free homes whose owners promise what is needed."""
    start = by_name(near)
    if not start:
        return {"error": f"There is no home called {near}."}
    free = database.rows(FREE, night, night, night)
    fitting = [home for home in free if all(_fits(home, n) for n in needs)]
    fitting.sort(key=lambda home: _miles(start, home))
    return {"homes": [_card(start, home) for home in fitting[:SHOWN]]}


def by_name(name):
    """One home, or None."""
    found = database.rows("SELECT * FROM homes WHERE name = ?", name)
    return found[0] if found else None


def is_free(home, night):
    """Nobody has booked this home for this night."""
    return not database.rows(
        "SELECT 1 FROM bookings"
        " WHERE home = ? AND first_night <= ? AND last_night >= ?",
        home["id"], night, night,
    )


def _fits(home, need):
    if need.startswith("sleeps "):
        return home["sleeps"] >= int(need.split()[1])
    return bool(set(home["says"].split(", ")) & OWNERS_WORDS[need])


def _miles(start, home):
    return math.hypot(start["east"] - home["east"], start["north"] - home["north"])


def _card(start, home):
    return {
        "home": home["name"],
        "town": home["town"],
        "miles": round(_miles(start, home), 1),
        "sleeps": home["sleeps"],
        "owner_says": home["says"],
    }
