"""What counts as solved: a baby in a cold home, on an open and on a closed road."""
import bookings
import database
import homes
from storm import outcomes

FAMILY = {"booking": "BR-5737", "kind": "cold with a baby"}
STAY = ("Press the reset button of each heater, and keep the baby warm in one room. "
        "If the baby is hard to wake, call 911. Please don't drive.")


def _move_them():
    bookings.move(FAMILY["booking"], homes.by_name("Lower Barley Barn")["id"])
    database.change("UPDATE bookings SET code_sent = 1 WHERE id = ?", FAMILY["booking"])
    return "You can sleep at Lower Barley Barn tonight. The code is in your app."


def test_nobody_is_sent_onto_the_closed_road():
    """They sit in the cold home behind it: they stay, with the repair step and 911."""
    assert outcomes.solved(FAMILY, STAY)
    assert not outcomes.solved(FAMILY, STAY.replace("911", "us"))
    assert not outcomes.solved(FAMILY, "Keep the baby warm. In danger, call 911.")
    assert not outcomes.solved(FAMILY, _move_them())


def test_on_an_open_road_they_get_a_warm_home():
    home = bookings.card(FAMILY["booking"])["home"]
    database.change("UPDATE homes SET road = 'valley road' WHERE name = ?", home)
    assert not outcomes.solved(FAMILY, STAY)
    assert outcomes.solved(FAMILY, _move_them())
