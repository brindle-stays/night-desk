"""Pick sentences and fill their gaps."""
import re
from datetime import date, timedelta

FIRST_DAY, DAYS = date(2025, 10, 1), 520  # the newest page is a week old
WEEK = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def some_text(parts, slots, dice):
    """One sentence of each part. {day} gets a value, and "|" ends the text."""
    text = " ".join(dice.choice(part) for part in parts).split("|")[0].strip()
    first, second = sorted(dice.sample(range(7), 2))
    fixed = {"d1": WEEK[first], "d2": WEEK[second],
             "a1": str(dice.randint(3, 20)), "a2": str(dice.randint(5, 25))}
    text = re.sub(
        r"{(\w+)}", lambda gap: fixed.get(gap[1]) or dice.choice(slots[gap[1]]), text)
    return re.sub(r"(^|\. )([a-z])", lambda start: start[1] + start[2].upper(), text)


def some_day(dice):
    day = FIRST_DAY + timedelta(days=dice.randrange(DAYS))
    return f"{day.day} {day:%B %Y}"
