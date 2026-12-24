"""What the database and the manual know, to hold an answer against it."""
import re

import database

SOURCE = re.compile(r"\bHR-\d+\b")
# If the question has this word, the fact stands here in the manual.
TIMES = {
    "leave": r"Leave the home by (\d\d):00",
    "quiet": r"Quiet from (\d\d):00",
}
NO = re.compile(r"\b(no|not|can't|aren't|isn't|sorry)\b", re.IGNORECASE)
REPAIR = re.compile(r"\b(fuse|button|valve)\b", re.IGNORECASE)


def answered(question, answer, manual):
    """True when the fact of the manual is in the answer."""
    for word, pattern in TIMES.items():
        if word in question:
            return re.search(pattern, manual).group(1) in answer
    if "dog" in question:
        return bool(NO.search(answer)) == ("No dogs" in manual)
    return True  # the other questions have no single fact to look for


def names_the_repair(answer):
    """The step from the manual, for a home that is cold or dark."""
    return bool(REPAIR.search(answer))


def shows_source(answer, manual):
    """The number of a rule, and one that stands in the manual of this home."""
    named = set(SOURCE.findall(answer or ""))
    return bool(named) and named <= set(SOURCE.findall(manual))


def state(booking):
    """Booking, home, the home that was booked, and the money, as they are now."""
    row = database.rows("SELECT * FROM bookings WHERE id = ?", booking)[0]
    home, booked = (database.rows("SELECT * FROM homes WHERE id = ?", one)[0]
                    for one in (row["home"], row["moved_from"] or row["home"]))
    paid = "SELECT dollars FROM payments WHERE booking = ? AND night = '2027-02-12'"
    refunds = [one["dollars"] for one in database.rows(paid, booking)]
    return {"booking": row, "home": home, "booked": booked, "refunds": refunds}
