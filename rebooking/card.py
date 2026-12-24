"""The approval card: one question to a person, saved in a file, with a time limit."""
import json
import textwrap

import bookings
from rebooking import night

FILE = night.RUN / "approval.json"
UNTIL = "07:30"


def ask(values):
    """The question, and next to it what a person has to see to answer it."""
    booking = bookings.card(values["booking"])
    paid = sum(one["dollars"] for one in booking["refunds"])
    _write({
        "question": f"Pay ${values['dollars']} to {booking['guest']}?",
        "values": values,
        "evidence": {
            "reason": values["reason"],
            "paid before": f"${paid}",
            "together": f"${paid + values['dollars']}, and the desk may pay $200 alone",
            "proof": "no receipt in the case",
            "moved": f"from {booking['moved_from']} to {booking['home']}",
        },
        "until": UNTIL, "answer": None, "by": None,
    })


def answer(word, person):
    _write(read() | {"answer": word, "by": person})


def read():
    return json.loads(FILE.read_text(encoding="utf-8")) if FILE.exists() else None


def is_late(time):
    """Is this after the limit? The night begins at 22:00."""
    return _minutes(time) > _minutes(read()["until"])


def show():
    card = read()
    print(card["question"])
    for name, fact in card["evidence"].items():
        print(textwrap.fill(fact, 86, initial_indent=f"  {name:<12} ",
                            subsequent_indent=" " * 15))
    print(f"  {'answer by':<12} {card['until']}, and no answer is a no")
    print(f"  {'answer':<12} {card['answer'] or 'none yet'}")


def _minutes(time):
    hours, minutes = map(int, time.split(":"))
    return (hours - 22) % 24 * 60 + minutes


def _write(card):
    FILE.write_text(json.dumps(card, indent=1), encoding="utf-8")
