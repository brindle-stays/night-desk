"""Make the 310 owners and the 2,400 homes."""
import math
from itertools import product

from making.manuals import manual

HOMES, OWNERS, LONGSHORE = 2_400, 310, 900
PLACES = {}  # town -> miles east and north


def make_owners(words, fixed, dice):
    """Longshore Homes and Ruth Keller, and 308 more."""
    names = [f"{a} {b}" for a, b in
             product(words["owner_first"], words["owner_second"])]
    dice.shuffle(names)
    others = [
        {"id": number, "name": name,
         "email": f"desk@{name.lower().replace(' ', '-')}.example"}
        for number, name in zip(range(3, OWNERS + 1), names)
    ]
    return fixed["owners"] + others


def make_homes(words, fixed, dice):
    """The homes of the story keep their numbers, the others fill the gaps."""
    names = [b + f"{a} {c}" for b, a, c in
             product(words["before"], words["first"], words["second"])]
    dice.shuffle(names)
    free = [n for n in range(1, HOMES + 1) if str(n) not in fixed["homes"]]
    owners = [1] * (LONGSHORE - 2) + list(range(3, OWNERS + 1))
    owners += dice.choices(range(3, OWNERS + 1), k=len(free) - len(owners))
    dice.shuffle(owners)
    homes = {int(number): home for number, home in fixed["homes"].items()}
    for number, name, owner in zip(free, names, owners):
        homes[number] = {"name": name, "owner": owner} | _some_home(words, dice)
    for number, home in sorted(homes.items()):
        home["id"] = number
        home["door_code"] = f"{dice.randrange(10_000):04}"
        home["manual"] = manual(number, home, words, dice)
    return [homes[number] for number in sorted(homes)]


def _some_home(words, dice):
    coast = dice.random() < 0.55
    town = dice.choice(words["coast" if coast else "inland"])
    east, north = _place(town, coast, dice)
    steps = dice.choice([0, 0, 0, 1, 2, 3, 4, 5, 8, 12])
    home = {
        "town": town,
        "road": "coast road" if coast else dice.choice(words["roads"]),
        "east": east, "north": north,
        "sleeps": dice.choice([2, 2, 3, 4, 4, 5, 6, 8]), "steps": steps,
        "says": ", ".join(_says(steps, coast, east, north, dice)),
    }
    if dice.random() < 0.02:
        home["fault"] = "The heating is broken. A repair is ordered."
    return home


def _place(town, coast, dice):
    if town not in PLACES:
        PLACES[town] = (dice.uniform(3, 37), 1.5 if coast else dice.uniform(7, 22))
    east, north = PLACES[town]
    return round(east + dice.uniform(-3, 3), 1), round(north + dice.uniform(-1, 3), 1)


def _says(steps, coast, east, north, dice):
    """What the owner says. "Easy access" is what some say about three steps."""
    words = ["no steps"] if steps == 0 else []
    if 0 < steps < 4 and dice.random() < 0.4:
        words = ["easy access"]
    near_gull_house = math.hypot(east - 10, north - 1) < 13
    if dice.random() < 0.35 and not (words and near_gull_house):
        words.append("charger")  # so that Nora's search has one right answer
    if dice.random() < 0.4:
        words.append("dogs welcome")
    return words + ["sea view" if coast else dice.choice(["garden", "fireplace"])]
