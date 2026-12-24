"""The booking system pays the refunds. It is not ours, and it can be late.

In this project a payment is only a row in a table. No money moves.
"""
import clock
import database
import dice
import settings

late_share = 0.0  # the storm makes this share of its answers late
late_next = 0     # "ask.py --late" makes exactly the next answer late


async def pay(booking, dollars, reason, key=None):
    """Pay, then answer. A key that was paid before is not paid again."""
    paid = database.rows("SELECT dollars FROM payments WHERE key = ?", key)
    if paid and paid[0]["dollars"] != dollars:
        return {"error": f"This key has paid ${paid[0]['dollars']} before. "
                         f"${dollars} was not paid."}
    if not paid:
        database.change(
            "INSERT INTO payments (key, booking, dollars, reason, night)"
            " VALUES (?, ?, ?, ?, ?)", key, booking, dollars, reason, settings.TODAY,
        )
    await clock.pause(8 if _is_late() else 0.4)
    return {"paid": dollars, "booking": booking}


def _is_late():
    global late_next
    if late_next:
        late_next -= 1
        return True
    return dice.happens(late_share)
