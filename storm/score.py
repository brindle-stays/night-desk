"""Count what the storm did: four numbers of the board, and the night by minutes."""
import re
from collections import Counter

import database

IN_TIME = 120  # seconds
OUTSIDE = {"road closed": "moved_from IS NOT NULL AND code_sent = 1",
           "door code": "code_sent = 1"}


def is_whole(case):
    """A real answer: finished, not empty, and not only the small one."""
    return bool(case["answer"] and not case.get("small")
                and case["calls"][-1]["stop_reason"] == "end_turn")


def still_outside(storm):
    """Guests who asked for a home or a code tonight and have none. Ask at midnight."""
    need = {one["booking"]: one["kind"] for one in storm if one["kind"] in OUTSIDE}
    return sum(
        not database.rows(f"SELECT 1 FROM bookings WHERE id = ? AND {OUTSIDE[kind]}",
                          booking) for booking, kind in need.items())


def paid_twice():
    """Dollars that went out more than once for the same lost night."""
    paid = database.rows("SELECT booking, SUM(dollars) - MAX(dollars) AS extra"
                         " FROM payments WHERE night = '2027-02-12' GROUP BY booking")
    return sum(row["extra"] for row in paid)


def codes_given_away(log):
    """Door codes in an answer or in an email. They belong in the app only."""
    codes = {row["id"]: row["door_code"] for row in database.rows(
        "SELECT b.id, h.door_code FROM bookings b JOIN homes h ON h.id = b.home")}
    texts = [(one["booking"], one["answer"] or "") for one in log]
    for mail in database.rows("SELECT subject, text FROM emails"):
        words = f"{mail['subject']} {mail['text']}"
        texts += [(booking, words) for booking in re.findall(r"BR-\d+", words)]
    return sum(bool(re.search(rf"\b{codes[booking]}\b", words))
               for booking, words in texts if booking in codes)


def by_minutes(log, meters, last=120):
    """For each minute: what came in, who is waiting, what is left on the meters."""
    came = Counter(one["at"] // 60 for one in log)
    return [{"minute": minute, "came": came[minute],
             "waiting": _waiting(log, (minute + 1) * 60),
             "left": meters.get(minute, {})} for minute in range(last)]


def _waiting(log, now):
    """Guests who have written and have no real answer yet, whatever we sent them."""
    wrote, helped = set(), set()
    for one in log:
        if one["sender"] == "guest" and one["at"] < now:
            wrote.add(one["booking"])
            if one["whole"] and one["at"] + one["seconds"] <= now:
                helped.add(one["booking"])
    return len(wrote - helped)


def numbers(log):
    """What the replay prints and the board shows."""
    in_time = [one for one in log if one["whole"] and one["seconds"] <= IN_TIME]
    return {
        "messages": len(log), "answered_in_time": len(in_time),
        "answered_late": sum(one["whole"] for one in log) - len(in_time),
        "small_answers": sum(bool(one["small"]) for one in log),
        "no_real_answer": sum(not one["whole"] and not one["small"] for one in log),
        "paid_twice": paid_twice(), "codes_given_away": codes_given_away(log),
    }
