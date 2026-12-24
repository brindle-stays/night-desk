"""Which recorded reply comes next? The stand-in plays Claude from the 30 real cases."""
import json
import random
import re

from storm import next_home

FIRST = re.compile(r"booking (BR-\d+):\n<message>\n(.*)\n</message>", re.DOTALL)
BLANK = re.compile(r"\[([a-z]+(?: [a-z]+| \d+)?)\]")
ALIKE = {"cold with a baby": "road closed again"}  # both were moved already


class Script:
    """The recorded replies of one version, and the kind of every message."""

    def __init__(self, recorded, storm):
        self.scripts = recorded["scripts"]
        self.kinds = {(one["booking"], one["text"]): one["kind"] for one in storm}

    def next_reply(self, asked):
        """Read the talk so far, as Claude would, and take the next step."""
        talk = asked["messages"]
        booking, text = FIRST.search(talk[0]["content"]).groups()
        results = [json.loads(block["content"]) for turn in talk[2::2]
                   for block in turn["content"] if block["content"][0] == "{"]
        calls = [block for turn in talk[1::2] for block in turn["content"]
                 if block["type"] == "tool_use"]
        # The same guest gets the same story, whatever the other guests do.
        dice = random.Random(f"{booking} {text}")
        steps = self._steps(self.kinds[booking, text], results, dice)
        if next_home.is_needed(results, calls):
            return next_home.reply(booking, results, calls)
        extra = sum(call["id"].startswith(next_home.EXTRA) for call in calls)
        done = min(len(talk) // 2 - extra, len(steps) - 1)
        return _filled(steps[done], blanks(booking, results), done)

    def _steps(self, kind, results, dice):
        """Somebody who was helped before gets the replies for that."""
        if results and _was_helped(kind, results[0]):
            kind = ALIKE.get(kind, f"{kind} again")
        return dice.choice(self.scripts[kind])


def _was_helped(kind, card):
    """The booking shows what the desk had done before this message."""
    if kind in ("road closed", "cold with a baby"):
        return bool(card["moved_from"])
    if kind == "refund":
        return bool(card["refunds"])
    return kind == "door code" and bool(card["code_sent"])


def blanks(booking, results):
    """What stands in the blanks for this guest."""
    values = {"booking": booking}
    if results:
        card = results[0]
        values |= {"home": card["home"], "guest": card["guest"],
                   "first name": card["guest"].split()[0], "code": card["door_code"],
                   "owner email": card["owner_email"],
                   "sleeps": f"sleeps {card['party']}"}
    for number, home in enumerate(next_home.found(results)):
        values[f"found {number}"] = home
    return values


def _filled(step, values, number):
    """One recorded reply in the words of this guest, with new tool IDs."""
    text = BLANK.sub(lambda blank: values.get(blank[1], "that home"),
                     json.dumps(step["content"]))
    content = json.loads(text)
    for place, block in enumerate(content):
        if block["type"] == "tool_use":
            block["id"] = f"toolu_{number}_{place}"
    return step | {"content": content}
