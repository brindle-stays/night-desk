"""The three steps that change the world, and what they trust after a restart.

conversation  nothing is looked up: only the talk knows what was done
record        our own record is read first
world         the other side is asked: with the same key, a payment is safe to repeat
"""
import json
import os

import booking_system
import clock
import tools
from rebooking import events

STEPS = {"move": "move_guest", "refund": "refund", "code": "send_door_code"}
SAFE = {
    "move_guest": " Safe to repeat: a guest who is there already isn't moved again.",
    "refund": " Safe to repeat: the bank pays one key only once, and the key is the "
              "booking and the night.",
    "send_door_code": " Safe to repeat.",
}


class Steps:
    def __init__(self, trust, stop_after=None, list_behind=False):
        self.trust = trust
        self.list_behind = list_behind
        self.stop_after = STEPS.get(stop_after)

    async def run(self, name, values):
        """Looking is free. A change is written down before it and after it."""
        if name not in SAFE:
            result = await tools.run(name, values)
            return self._behind(result) if self.list_behind else result
        if self.trust != "conversation" and events.is_done(name):
            return "Our record says: already done. Nothing was done now."
        events.add("started", step=name)
        result = await self._change(name, values)
        if name == self.stop_after:
            os._exit(9)  # no goodbye: done in the world, and not written down
        events.add("done", step=name, result=result)
        return result

    @staticmethod
    def _behind(result):
        """A bank's list of payments is often minutes late. Nobody sees this one yet."""
        if '"refunds"' not in result or events.is_done("refund"):
            return result
        return json.dumps(json.loads(result) | {"refunds": []})

    async def _change(self, name, values):
        """In "world" the tools of the desk do it: they are safe to repeat."""
        if self.trust != "world" and name == "refund":
            key = f"{values['booking']} {clock.now()}"  # new each time: no protection
            return json.dumps(await booking_system.pay(**values, key=key))
        return await tools.run(name, values)
