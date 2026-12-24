"""Is this home right for this family tonight? Code looks and names what is wrong."""
import database
import homes
import settings
from rebooking import night

CLOSED = "SELECT 1 FROM closures WHERE road = ? AND night = ?"


def problems(booking, name):
    """An empty list means: they can sleep there."""
    home = homes.by_name(name)
    if not home:
        return ["no such home"]
    guest = database.rows("SELECT * FROM bookings WHERE id = ?", booking)[0]
    note, manual = guest["note"], home["manual"]
    found = {
        "on the closed road": database.rows(CLOSED, home["road"], settings.TODAY),
        "not free": not homes.is_free(home, settings.TODAY),
        "too small": home["sleeps"] < guest["party"],
        "a known fault": "Known faults: none." not in manual,
        f"{home['steps']} steps": "wheelchair" in note and home["steps"],
        "no charger": "Electric car" in note and "charger" not in home["says"],
    }
    return [problem for problem, true in found.items() if true]


def together(choice):
    """The same for many families. Two families in one home is a problem too."""
    taken, found = set(), {}
    for booking, name in choice.items():
        wrong = problems(booking, name)
        if name in taken:
            wrong.append("given to two families")
        taken.add(name)
        if wrong:
            found[booking] = wrong
    return found


def wrong_tonight():
    """Free homes with a broken promise, and with a fault: code knows them all."""
    promise = {"no steps", "easy access"}
    broken, faulty = set(), set()
    for home in night.free_homes():
        if home["steps"] and promise & set(home["says"].split(", ")):
            broken.add(home["name"])
        if "Known faults: none." not in home["manual"]:
            faulty.add(home["name"])
    return {"homes_with_a_broken_promise": broken, "homes_with_a_known_fault": faulty}


def good_door_and_no_fault(home):
    return not home["steps"] and "Known faults: none." in home["manual"]
