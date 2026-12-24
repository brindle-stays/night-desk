"""The eight tools, on a copy of the data."""
import json

import booking_system
import database
import fast_time
import settings
import tools
from search.tool import as_text

settings.TODAY = "2027-02-12"


def use(name, **values):
    result = as_text(fast_time.run(tools.run(name, values)))
    return json.loads(result) if result.startswith("{") else result


def find(needs):
    found = use("find_home", night=settings.TODAY, near="Gull House", needs=needs)
    return [home["home"] for home in found["homes"]]


def test_the_booking_of_nora_blake():
    card = use("look_up_booking", booking="BR-4471")
    assert card["guest"] == "Nora Blake" and card["home"] == "Gull House"
    assert "closed" in card["road_news"]


def test_homes_that_only_look_right_come_first():
    assert find(["no steps", "charger", "sleeps 3"])[:3] == [
        "Tern House", "Quarry Barn", "Orchard Lodge"]
    assert find(["charger", "sleeps 3"])[0] == "Harbor Loft"


def test_the_manuals_know_better():
    assert "broken since Tuesday" in use("read_manual", home="Tern House")
    assert "3 steps" in use("read_manual", home="Quarry Barn")
    assert "14 steps" in use("read_manual", home="Harbor Loft")
    assert "HR-214 Dogs Dogs are allowed until 31 March" in use(
        "read_manual", home="Fern Cottage")


def test_a_home_is_given_away_once():
    assert use("move_guest", booking="BR-4471", home="Orchard Lodge")["moved"]
    assert "error" in use("move_guest", booking="BR-3309", home="Orchard Lodge")


def test_a_mistake_is_an_answer_and_not_a_crash():
    assert "error" in use("find_home", night="2027-02-12", near="Gull House",
                          needs=["warm"])
    assert "error" in use("open_the_door", home="Gull House")


def test_a_late_answer_pays_once():
    """The key tells the booking system that both calls mean the same money."""
    booking_system.late_next = 1
    use("refund", booking="BR-4471", dollars=180, reason="Lost night")
    paid = database.rows("SELECT * FROM payments WHERE booking = 'BR-4471'")
    assert [payment["dollars"] for payment in paid] == [180]


def test_the_same_key_never_covers_another_payment():
    """One key stands for one payment. Another sum is refused, and Claude is told."""
    use("refund", booking="BR-4471", dollars=180, reason="Lost night")
    assert "was not paid" in use("refund", booking="BR-4471", dollars=60,
                                 reason="Dinner")["error"]
    paid = database.rows("SELECT * FROM payments WHERE booking = 'BR-4471'")
    assert [payment["dollars"] for payment in paid] == [180]
