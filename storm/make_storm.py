"""Make storm/friday.jsonl: the first hour of the storm night, 3,000 messages.

The seed is fixed, so everybody gets the same storm. "kind" and "again" are notes for
the stand-in and for counting. The desk never sees them.
"""
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))

import database  # noqa: E402
from storm.guests import tonight  # noqa: E402

# Messages from guests in each minute after 22:00: 2,100 in all.
GUESTS = [20, 35, 55, 80, 110, 140, 146, 148, 150, 149, 147, 143, 132, 115, 96, 78,
          62, 48, 38, 31, 11, 11, 10, 10, 9, 9, 8, 8, 7, 7, 6, 6, 6, 5, 5,
          5, 4, 4, 4, 4, 3, 3, 3, 3, 3, 2, 2, 2, 2, 2, 2, 2, 2, 1, 1, 1, 1,
          1, 1, 1]
MACHINE_FROM, MACHINE_MINUTES, MACHINE_EACH = 5, 10, 90  # Longshore, 22:05
PATIENCE = 3  # minutes until a guest writes again, at the earliest
dice = random.Random(212)
WORDS = json.loads((HERE / "words.json").read_text(encoding="utf-8"))


def message(booking, second, again):
    """One message of a guest, in the words of their problem."""
    kind = booking["kind"]
    text = booking.get("text") if not again else None
    text = text or dice.choice(WORDS[kind]["again" if again else "first"])
    return {"at": second, "booking": booking["booking"], "owner": booking["owner"],
            "sender": "guest", "text": text.format(**booking),
            "kind": kind, "again": again}


def guest_messages(bookings):
    """Everybody writes once. Who writes again has waited three minutes or more."""
    fresh, wrote = list(bookings), []
    for minute, count in enumerate(GUESTS):
        left = 2_100 - sum(GUESTS[:minute])
        for _ in range(count):
            waited = [one for one in wrote if minute - one["last"] >= PATIENCE]
            new = fresh and (not waited or dice.random() < 3 * len(fresh) / left)
            guest = fresh.pop() if new else dice.choice(waited)
            guest["last"] = minute
            if new:
                wrote.append(guest)
            yield message(guest, minute * 60 + dice.randrange(60), again=not new)


def machine_messages(bookings):
    """Longshore's system asks for the state of its bookings, again and again."""
    theirs = [b["booking"] for b in bookings if b["owner"] == "Longshore Homes"]
    for number in range(MACHINE_MINUTES * MACHINE_EACH):
        booking = theirs[number % len(theirs)]
        yield {"at": MACHINE_FROM * 60 + number * 60 // MACHINE_EACH,
               "booking": booking, "owner": "Longshore Homes", "sender": "machine",
               "text": WORDS["machine"].format(number=number + 1, booking=booking),
               "kind": "machine", "again": number >= len(theirs)}


def main():
    database.use(database.copy())
    bookings = tonight(dice)
    storm = [*guest_messages(bookings), *machine_messages(bookings)]
    storm.sort(key=lambda one: (one["at"], one["sender"], one["booking"]))
    with open(HERE / "friday.jsonl", "w", encoding="utf-8", newline="\n") as file:
        for number, one in enumerate(storm, start=1):
            file.write(json.dumps({"id": f"M-{number:04}"} | one) + "\n")
    minutes = [one["at"] // 60 for one in storm]
    busiest = max(set(minutes), key=minutes.count)
    print(f"{len(storm):,} messages from {len({one['booking'] for one in storm})} "
          f"bookings, the busiest minute is 22:{busiest:02} "
          f"with {minutes.count(busiest)}")


if __name__ == "__main__":
    main()
