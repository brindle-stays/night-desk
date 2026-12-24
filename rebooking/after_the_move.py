"""Nora's family is in Orchard Lodge: set this scene without Claude, free of charge.

python rebooking/after_the_move.py     then go on with approve.py
"""
import asyncio

import desk_folder  # noqa: F401

from rebooking import events, night
from rebooking.steps import Steps


async def main():
    night.fresh()
    events.add("message", booking=night.NORA, text="Where can we sleep tonight?")
    steps = Steps("world")
    await steps.run("move_guest", {"booking": night.NORA, "home": "Orchard Lodge"})
    await steps.run("refund", {"booking": night.NORA, "dollars": 180,
                               "reason": "Lost night, the coast road is closed."})
    await steps.run("send_door_code", {"booking": night.NORA})
    night.show()


if __name__ == "__main__":
    asyncio.run(main())
