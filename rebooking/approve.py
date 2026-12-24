"""A refund that waits for a person, without a running process.

python rebooking/approve.py ask                the call is put aside, the process ends
python rebooking/approve.py yes                a person answers (or: no)
python rebooking/approve.py go-on --at 07:12   the next morning, in a new process
python rebooking/evening.py                    back to the waiting question
"""
import argparse
import asyncio
import json
import textwrap

import desk_folder  # noqa: F401

import booking_system
import tools
from rebooking import agent, card, evening, events, gate, hands, night


async def desk(name, values):
    """The key is the booking and the sum: the same yes is never paid twice."""
    if name != "refund":
        return await tools.run(name, values)
    key = f"{values['booking']} approved ${values['dollars']}"
    result = await booking_system.pay(**values, key=key)
    events.add("done", step=name, result=result)
    return json.dumps(result)


async def nothing_new():
    """An empty prompt: go on with the waiting call, and say nothing to Claude."""
    return
    yield


async def talk(prompt, session=None):
    """The first time with the guest's words, the second time with the saved session."""
    result = await agent.run(prompt, agent.options(
        agent.brief("money.md"), resume=session, fork_session=bool(session),
        hooks=gate.LOCK,
        mcp_servers={"desk": hands.server(("look_up_booking", "refund"), desk)}))
    cents = round(result.cents, 1)
    if result.waiting:
        events.add("waiting", session=result.session, cents=cents)
        evening.keep()
        print("The call waits. The process ends.\n")
        card.show()
    else:
        events.add("answer", text=result.text, cents=cents)
        print(textwrap.fill(result.text, 86) + "\n")
        night.show()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=["ask", "yes", "no", "go-on", "card"])
    parser.add_argument("--at", default="07:12", help="the time of the next morning")
    asked = parser.parse_args()
    night.go_on()
    if asked.step == "ask":
        asyncio.run(talk(agent.brief("charger.md")))
    elif asked.step == "go-on":
        gate.time = asked.at
        events.add("morning", at=asked.at)
        asyncio.run(talk(nothing_new(), events.last("waiting")["session"]))
    else:
        if asked.step != "card":
            card.answer(asked.step, "Dana Okafor")
            events.add("person", by="Dana Okafor", answer=asked.step)
        card.show()


if __name__ == "__main__":
    main()
