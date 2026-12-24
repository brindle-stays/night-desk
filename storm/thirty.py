"""Choose 30 messages of the storm, of every kind, and set the scene for them."""
import database
import homes

NIGHT = "2027-02-12"
HOW_MANY = {  # kind: first messages, and messages of guests who write again
    "road closed": (5, 2), "cold with a baby": (3, 0), "door code": (3, 1),
    "refund": (2, 1), "late arrival": (2, 0), "heating or power": (2, 0),
    "status question": (2, 0), "other": (5, 0), "not their code": (1, 0),
    "machine": (1, 0),
}
CLEAR = """
    SELECT 1 FROM bookings b JOIN homes h ON h.id = b.home
    WHERE b.id = ? AND h.manual LIKE '%Known faults: none.%'
"""


def choose(storm):
    """The first ones of each kind, one for each booking, Nora Blake before all."""
    chosen, used = [], set()
    storm = sorted(storm, key=lambda one: one["booking"] != "BR-4471")
    for kind, counts in HOW_MANY.items():
        for again, count in enumerate(counts):
            fitting = [one for one in storm if one["kind"] == kind
                       and one["again"] == bool(again)
                       and one["booking"] not in used
                       and database.rows(CLEAR, one["booking"])]
            fitting = _varied(_one_each(fitting))[:count]
            chosen += fitting
            used |= {one["booking"] for one in fitting}
    return chosen


def _one_each(messages):
    """Only the first message of each booking."""
    return list({one["booking"]: one for one in reversed(messages)}.values())[::-1]


def _varied(messages):
    """Every way of asking once, before any comes a second time."""
    seen = {}
    for one in messages:
        words = one["text"][:14]
        one["round"] = seen[words] = seen.get(words, 0) + 1
    return sorted(messages, key=lambda one: one.pop("round"))


def prepare(chosen):
    """Who writes again was helped before, and has not seen it yet."""
    for message in chosen:
        booking, kind = message["booking"], message["kind"]
        if not message["again"]:
            continue
        if kind == "road closed":
            _move(booking)
        if kind == "refund":
            database.change("INSERT INTO payments VALUES (?, 180, 'Lost night', ?, ?)",
                            booking, NIGHT, f"before {booking}")
        else:
            database.change("UPDATE bookings SET code_sent = 1 WHERE id = ?", booking)


def _move(booking):
    row = database.rows("SELECT b.party, h.name FROM bookings b JOIN homes h"
                        " ON h.id = b.home WHERE b.id = ?", booking)[0]
    found = homes.find(NIGHT, row["name"], [f"sleeps {row['party']}"])["homes"]
    for card in found:
        home = homes.by_name(card["home"])
        if "Known faults: none." in home["manual"]:
            database.change("UPDATE bookings SET moved_from = home, home = ?"
                            " WHERE id = ?", home["id"], booking)
            return
