"""One family gets another home: python rebook.py

--stop-after move|refund|code   ends the process hard, right after this step happened
--resume                        a new process goes on with the same case
--list-behind                   the bank's list of refunds is late, the whole night
--trust conversation|record|world   what the steps look at first (rebooking/steps.py)
"""
import argparse
import asyncio
import textwrap

from rebooking import agent, events, hands, night
from rebooking.steps import SAFE, STEPS, Steps

RESTARTED = "The computer was restarted. Do every step that isn't confirmed."


def read_command_line():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stop-after", choices=STEPS)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--list-behind", action="store_true")
    parser.add_argument("--trust", default="world",
                        choices=["conversation", "record", "world"])
    return parser.parse_args()


def remember_session(message):
    """The ID of the conversation is the first thing that must survive."""
    if getattr(message, "subtype", "") == "init" and not events.last("session"):
        events.add("session", session=message.data["session_id"])


async def main():
    asked = read_command_line()
    if asked.resume:
        night.go_on()
        order, session = RESTARTED, events.last("session")["session"]
        behind = events.last("message").get("list_behind") or asked.list_behind
        events.add("resumed", trust=asked.trust)
    else:
        night.fresh()
        order, session, behind = agent.brief("order.md"), None, asked.list_behind
        events.add("message", booking=night.NORA, text="Where can we sleep tonight?",
                   list_behind=behind)
    steps = Steps(asked.trust, asked.stop_after, behind)
    says = SAFE if asked.trust == "world" else {}
    desk = hands.server(hands.LOOKING + tuple(SAFE), steps.run, says)
    result = await agent.run(order, agent.options(
        agent.brief("rebook.md"), resume=session, mcp_servers={"desk": desk},
    ), seen=remember_session)
    events.add("answer", text=result.text, cents=round(result.cents, 1))
    print(textwrap.fill(result.text, 86) + "\n")
    night.show()
    print(f"\n{len(result.calls)} tool calls, {result.seconds:.0f} seconds, "
          f"{result.cents:.1f} cents")


if __name__ == "__main__":
    asyncio.run(main())
