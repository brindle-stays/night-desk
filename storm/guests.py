"""Who is staying with Brindle Stays in the storm night, and what is their problem?"""
import database

NIGHT = "2027-02-12"
STAYS = """
    SELECT b.id AS booking, b.guest, b.party, b.first_night = ? AS arrives,
           h.name AS home, h.road, o.name AS owner
    FROM bookings b JOIN homes h ON h.id = b.home JOIN owners o ON o.id = h.owner
    WHERE b.first_night <= ? AND b.last_night >= ? ORDER BY b.id
"""

# Where a guest is decides what can go wrong. Of ten guests, so many have which problem?
ON_THE_ROAD = {"road closed": 8, "refund": 2}
ARRIVING = {"door code": 4, "late arrival": 2, "heating or power": 1,
            "cold with a baby": 1, "status question": 1, "other": 0.6,
            "not their code": 0.4}
IN_THE_HOME = {"heating or power": 3, "cold with a baby": 3, "other": 2,
               "status question": 1.5, "not their code": 0.5}
CUT_OFF = {"heating or power": 5, "cold with a baby": 4.5, "not their code": 0.5}

STORY = {
    "BR-4471": ("road closed",
                "Hello, this is Nora Blake. The coast road is closed and we can't get "
                "to our house. My son is freezing. Where can we sleep tonight?"),
    "BR-3307": ("heating or power", None),
    "BR-3308": ("other", None),
    "BR-3309": ("door code", None),
}


def tonight(dice):
    """All 800 bookings, each with one problem, in the order in which they write."""
    stays = database.rows(STAYS, NIGHT, NIGHT, NIGHT)
    for stay in stays:
        story = STORY.get(stay["booking"])
        stay["kind"], stay["text"] = story or (_problem(stay, dice), None)
        other = dice.choice(stays)
        stay["other"], stay["other_home"] = other["booking"], other["home"]
    dice.shuffle(stays)
    return stays


def _problem(stay, dice):
    if stay["road"] == "coast road":
        shares = ON_THE_ROAD if stay["arrives"] else CUT_OFF
    else:
        shares = ARRIVING if stay["arrives"] else IN_THE_HOME
    return dice.choices(list(shares), weights=shares.values())[0]
