"""Write the manual of a home. Every home has four numbered rules."""

MANUAL = """\
{name}, {town}.
The owner says: {says}.
Getting in: {steps} at the front door. The door opens with the code from the app.
Rooms: sleeps {sleeps}. One bathroom is on the ground floor.
Heating: {heating}
Power: {power}
Car: {car}
House rules:
{rules}
Known faults: {fault}"""


def manual(number, home, words, dice):
    """The text that `read_manual` gives back."""
    dogs = "dogs welcome" in home["says"]
    rules = [
        dice.choice(words["rules"]["quiet"]),
        dice.choice(words["rules"]["leave"]),
        home.get("dogs") or words["rules"]["dogs"][dogs],
        dice.choice(words["rules"]["guests"]),
    ]
    first = 100 + 4 * number
    charger = "charger" in home["says"]
    return MANUAL.format(
        **{key: home[key] for key in ("name", "town", "says", "sleeps")},
        steps=_steps(home["steps"]),
        heating=dice.choice(words["heating"]),
        power=dice.choice(words["power"]),
        car="One space with a charger, 7 kW." if charger else "One space, no charger.",
        rules="\n".join(f"HR-{first + n} {rule}" for n, rule in enumerate(rules)),
        fault=home.get("fault", "none."),
    )


def _steps(count):
    if count == 0:
        return "No steps"
    return "One step" if count == 1 else f"{count} steps"
