"""The few messages that Claude declines, and the few answers that get long.

It depends on the message alone. Sent again unchanged, it goes wrong again.
"""
import random

import settings

REFUSED = 0.004      # so many messages are declined by the first model
LONG = 0.01          # so many answers need more room than usual
LONG_ANSWER = 1_600  # tokens


def with_trouble(step, asked):
    """The recorded reply, or what becomes of it for one of these messages."""
    luck = random.Random(asked["messages"][0]["content"]).random()
    if luck < REFUSED and asked["model"] == settings.MODEL:
        return step | {"content": [], "stop_reason": "refusal", "output": 0}
    if REFUSED < luck < REFUSED + LONG and step["stop_reason"] == "end_turn":
        return _long(step, asked["max_tokens"])
    return step


def _long(step, room):
    if room >= LONG_ANSWER:
        return step | {"output": LONG_ANSWER, "ms": step["ms"] * 4}
    half = [block | {"text": block["text"][:len(block["text"]) // 2]}
            for block in step["content"] if block["type"] == "text"]
    return {"content": half, "stop_reason": "max_tokens", "output": room,
            "ms": step["ms"] * 3}
