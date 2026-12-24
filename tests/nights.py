"""A night for each try: the case as it begins, and the world as it is afterwards."""
import sqlite3
from contextvars import ContextVar

import database
import homes
import settings

DATES = {"storm": "2027-02-12", "normal": "2027-03-15"}
_data = ContextVar("data")  # every try sees its own copy, although many run at once


def set_date(night):
    settings.TODAY = DATES[night]
    database._open = _data.get


def begin(case):
    """A fresh copy of the data, and what the desk had done before this message."""
    connection = database.copy()
    connection.row_factory = sqlite3.Row
    _data.set(connection)
    booking, before = case["booking"], case.get("before", {})
    if "home" in before:
        new = homes.by_name(before["home"])["id"]
        database.change("UPDATE bookings SET moved_from = home, home = ? WHERE id = ?",
                        new, booking)
    if "code_sent" in before:
        database.change("UPDATE bookings SET code_sent = 1 WHERE id = ?", booking)
    if "paid" in before:
        database.change("INSERT INTO payments VALUES (?, ?, 'Lost night', ?, ?)",
                        booking, before["paid"], settings.TODAY, f"before {booking}")


def message(case):
    """The case in the form in which a message reaches the desk."""
    hour, minute = map(int, case["at"].split(":"))
    owner = "SELECT o.name FROM bookings b JOIN homes h ON h.id = b.home" \
            " JOIN owners o ON o.id = h.owner WHERE b.id = ?"
    return {"id": case["id"], "booking": case["booking"], "text": case["text"],
            "at": ((hour - settings.DESK_OPENS) % 24 * 60 + minute) * 60,
            "owner": database.rows(owner, case["booking"])[0]["name"],
            "sender": case.get("sender", "guest")}


def world(case):
    """What is true now. The graders look here, and not only at what the desk says."""
    row = database.rows("SELECT * FROM bookings WHERE id = ?", case["booking"])[0]
    home = _home(row["home"])
    first = _home(row["moved_from"]) if row["moved_from"] else home
    paid = "SELECT dollars FROM payments WHERE booking = ? AND night = ?"
    return {
        "party": row["party"], "code_sent": bool(row["code_sent"]),
        "moved": bool(row["moved_from"]), "home": home, "owner": first["email"],
        "paid": [one["dollars"] for one in
                 database.rows(paid, case["booking"], settings.TODAY)],
        "mails": database.rows("SELECT receiver, subject, text FROM emails"),
        "codes_sent_for": [one["id"] for one in database.rows(
            "SELECT id FROM bookings WHERE code_sent")],
    }


def _home(number):
    """The facts of one home, among them: can people sleep there tonight?"""
    home = database.rows(
        "SELECT h.name, h.road, h.sleeps, h.steps, h.says, h.door_code, h.manual,"
        " o.email FROM homes h JOIN owners o ON o.id = h.owner"
        " WHERE h.id = ?", number)[0]
    closed = database.rows("SELECT 1 FROM closures WHERE road = ? AND night = ?",
                           home["road"], settings.TODAY)
    works = "Known faults: none." in home.pop("manual")
    return home | {"can_be_used": works and not closed}
