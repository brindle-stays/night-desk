"""The second choices, step by step. Each step helps with some kinds of failure only."""
import bookings
import casebook
import clock
import dice
import failures
import settings


def other_model():
    """A smaller one, with limits of its own."""
    return {"model": settings.SECOND_MODEL, "thinking": {"type": "disabled"}}


def more_room():
    return {"max_tokens": settings.MAX_TOKENS * 4}


HELPS = {
    "limit": [other_model],
    "growth": [other_model],
    "overload": [other_model],
    "server error": [other_model],
    "no connection": [],
    "money": [],
    "our mistake": [],
    "refusal": [other_model],
    "cut answer": [more_room],
    "full window": [],
}

BUSY = "{booking}: the desk is full. Come again in {wait} seconds."
SMALL = (
    "Hello, this is the Night Desk of Brindle Stays. Your message about booking "
    "{booking} has arrived, but we can't give you a full answer now. {road_news} "
    "Please stay where you are warm and safe, and write again in half an hour. If "
    "somebody is in danger, call 911. The day desk opens at 07:00."
)


def step_down(case, kind):
    """Take the next step that helps with this kind, or give up."""
    for step in HELPS[kind]:
        if step.__name__ not in case["steps"]:
            case["steps"].append(step.__name__)
            case["trouble"].append({"kind": kind, "step": step.__name__})
            case["changes"] |= step()
            return
    raise failures.Failed(kind)


def small_answer(case, reason):
    """The last step needs no Claude: short, honest, and only what we know."""
    message = case["message"]
    case["small"] = reason
    words = SMALL if message["sender"] == "guest" else BUSY
    known = bookings.card(message["booking"])
    return casebook.close(case, words.format(
        booking=message["booking"], road_news=known.get("road_news", ""),
        wait=case.get("retry_after")))


def push_back(case):
    """The line is full: say so at once, and when to come again."""
    case["status"] = 429
    case["retry_after"] = round(dice.between(60, 180))  # not all in the same second
    return small_answer(case, "the line is full")
