"""What the desk knows about one booking."""
import database
import settings

BOOKING = """
    SELECT b.id AS booking, b.guest, b.party, b.note, b.first_night, b.last_night,
           h.name AS home, h.town, h.road, o.name AS owner, o.email AS owner_email,
           m.name AS moved_from, h.door_code, b.code_sent
    FROM bookings b
    JOIN homes h ON h.id = b.home
    JOIN owners o ON o.id = h.owner
    LEFT JOIN homes m ON m.id = b.moved_from
    WHERE b.id = ?
"""


def card(booking):
    """The booking, the news about its road, and what was paid back already."""
    found = database.rows(BOOKING, booking)
    if not found:
        return {"error": f"There is no booking {booking}."}
    news = database.rows(
        "SELECT text FROM closures WHERE road = ? AND night = ?",
        found[0]["road"], settings.TODAY,
    )
    refunds = database.rows(
        "SELECT dollars, reason, night FROM payments WHERE booking = ?", booking
    )
    return found[0] | {
        "road_news": news[0]["text"] if news else "The road is open.",
        "refunds": refunds,
    }


def move(booking, home):
    """Give the guest another home. The code of the old one is worth nothing now."""
    database.change(
        "UPDATE bookings SET moved_from = home, home = ?, code_sent = 0 WHERE id = ?",
        home, booking,
    )
