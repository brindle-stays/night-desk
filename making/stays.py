"""Make the 6,000 bookings, 800 of them in the storm night, and February's refunds."""
from datetime import date, timedelta

BOOKINGS, STORM_NIGHT, LONGSHORE_THAT_NIGHT = 6_000, 800, 300
STORM = date(2027, 2, 12)
SEASON = date(2027, 1, 4), 230  # the first day, and how many days it goes on
KEPT_FREE = {2, 3, 4, 5}        # Harbor Loft, Tern House, Quarry Barn, Orchard Lodge


def make_bookings(homes, words, fixed, dice):
    """No home has two guests on the same night."""
    numbers = [n for n in range(1_001, 8_000) if str(n) not in fixed["bookings"]]
    dice.shuffle(numbers)
    made = [{"id": f"BR-{n}"} | b for n, b in fixed["bookings"].items()]
    for home, first, nights in _storm_stays(homes, made, dice):
        made.append(_booking(numbers.pop(), home, first, nights, words, dice))
    taken = {}
    for booking in made:
        taken.setdefault(booking["home"], []).append(booking)
    while len(made) < BOOKINGS:
        home = dice.choice(homes)
        first = SEASON[0] + timedelta(days=dice.randrange(SEASON[1]))
        new = _booking(numbers[-1], home, first, dice.randint(1, 7), words, dice)
        others = taken.setdefault(home["id"], [])
        if _covers(new, STORM) or any(_overlap(new, other) for other in others):
            continue
        numbers.pop()
        others.append(new)
        made.append(new)
    return made


def _storm_stays(homes, made, dice):
    """Two in three of these guests arrive on the storm night itself."""
    tonight = [b["home"] for b in made if b["first_night"] <= str(STORM)]
    free = [h for h in homes if h["id"] not in KEPT_FREE | set(tonight)]
    big = [home for home in free if home["owner"] == 1]
    small = [home for home in free if home["owner"] > 2]
    chosen = dice.sample(big, LONGSHORE_THAT_NIGHT - 1)
    chosen += dice.sample(small, STORM_NIGHT - len(tonight) - len(chosen))
    for home in chosen:
        early = dice.choice([0, 0, 0, 0, 1, 2])
        yield home, STORM - timedelta(days=early), early + dice.randint(1, 4)


def _booking(number, home, first, nights, words, dice):
    guest = dice.choice(words["guest_first"]), dice.choice(words["guest_last"])
    return {
        "id": f"BR-{number}", "home": home["id"], "guest": " ".join(guest),
        "party": dice.randint(1, home["sleeps"]),
        "first_night": str(first),
        "last_night": str(first + timedelta(days=nights - 1)),
        "note": dice.choice(words["notes"]),
    }


def _covers(booking, night):
    return booking["first_night"] <= str(night) <= booking["last_night"]


def _overlap(one, other):
    return (one["first_night"] <= other["last_night"]
            and other["first_night"] <= one["last_night"])


def refunds_paid_twice(bookings, dice):
    """31 refunds of $180 in February, each sent twice by the booking system."""
    february = [b for b in bookings if b["first_night"].startswith("2027-02")
                and not _covers(b, STORM)]
    for booking in dice.sample(sorted(february, key=lambda b: b["id"]), 31):
        for _ in range(2):
            yield booking["id"], 180, "Lost night", booking["first_night"]
