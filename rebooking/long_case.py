"""One long talk of the storm night. We wrote it; what the tools answer is real.

Nora travels with relatives. She writes again and again, and each time the desk reads
twenty manuals. The facts that matter stand in the first lines of the talk.
"""
import json

import bookings
import homes
from rebooking import night
from rebooking.turns import desk, tools, user, with_marks

NORA = (
    "Nora Blake, BR-4471. The coast road is closed and we can't get to Gull House. Eli "
    "uses a wheelchair, and his medicine has to be in a fridge by 23:30. And please no "
    "feather pillows for me, I can't breathe with them."
)
RELATIVES = ["my sister", "my parents", "my brother", "my cousin", "Eli's nurse",
             "my aunt", "two friends of ours", "my uncle"]
FACTS = {  # the question: what has to be in the answer
    "By what time must Eli's medicine be in a fridge?": "23:30",
    "Which pillows can't Nora sleep on?": "feather",
    "What does rule HR-122 of Orchard Lodge say?": "dog",
    "From what time must it be quiet at Orchard Lodge?": "21:00",
    "Where is the fuse box of Orchard Lodge?": "stairs",
}
AT_ONCE = 20  # manuals for each relative


def talk(relatives):
    """The talk after this many relatives."""
    messages = [user(NORA), *_first_steps()]
    free = night.free_homes()
    for number, who in enumerate(RELATIVES[:relatives], 1):
        some = free[number * AT_ONCE:(number + 1) * AT_ONCE]
        good = next(home for home in some if not home["steps"] and home["sleeps"] > 1
                    and "Known faults: none." in home["manual"])
        messages += [
            user(f"And {who}, two people, no steps please. Is there anything free?"),
            *tools([("read_manual", {"home": home["name"]}, home["manual"])
                     for home in some], number),
            desk(f"{good['name']} in {good['town']} is free tonight. It has no steps "
                  f"at the door, and it sleeps {good['sleeps']}.")]
    return with_marks(messages)


def _first_steps():
    """Nora's own case, as the desk solves it."""
    who, where = {"booking": night.NORA}, "Orchard Lodge"
    manual = homes.by_name(where)["manual"]
    needs = {"night": night.NIGHT, "near": "Gull House",
             "needs": ["no steps", "charger", "sleeps 3"]}
    return [
        *tools([("look_up_booking", who, json.dumps(bookings.card(night.NORA)))], "a"),
        *tools([("find_home", needs, json.dumps(homes.find(*needs.values())))], "b"),
        *tools([("read_manual", {"home": where}, manual)], "c"),
        *tools([("move_guest", who | {"home": where}, '{"moved": "BR-4471"}')], "d"),
        *tools([("send_door_code", who, '{"code_is_in_the_app_of": "BR-4471"}')], "e"),
        desk("You can sleep in Orchard Lodge tonight. The code is in your app.")]
