"""Send one message to the Night Desk: python ask.py BR-4471 "We can't get in." """
import argparse
import asyncio
from datetime import datetime

import httpx2
from anthropic import AsyncAnthropic

import booking_system
import bookings
import breaks
import casebook
import clock
import desk
import outage
import screen
import settings
import stream
import whole_case

NORA = ("Hello, this is Nora Blake. The coast road is closed and we can't get to our "
        "house. My son is freezing. Where can we sleep tonight?")
STAND_IN = "http://localhost:8600"


def read_command_line():
    parser = argparse.ArgumentParser()
    parser.add_argument("booking", nargs="?", default="BR-4471")
    parser.add_argument("text", nargs="?", default=NORA)
    parser.add_argument("--late", action="store_true",
                        help="the booking system answers its next payment late")
    parser.add_argument("--stream", action="store_true",
                        help="show the words as they are written")
    parser.add_argument("--standin", action="store_true",
                        help="ask the stand-in of standin.py, not Claude")
    parser.add_argument("--break", dest="way", choices=breaks.MIDDLE,
                        help="real Claude, and one reply breaks in the middle")
    parser.add_argument("--down", choices=("first", "all"),
                        help="our outage: the first model is down, or all of them")
    return parser.parse_args()


def set_up(asked):
    """What the flags change, and the night on which the message is played."""
    known = bookings.card(asked.booking)
    if "error" in known:
        raise SystemExit(known["error"])
    if not known["first_night"] <= settings.TODAY <= known["last_night"]:
        settings.TODAY = known["first_night"]
    settings.GIVE_UP_AFTER = 0  # one turn only: somebody is watching
    booking_system.late_next = 1 if asked.late else 0
    if asked.standin:
        desk.claude = AsyncAnthropic(api_key="none", base_url=STAND_IN, max_retries=0)
    if asked.way:
        line = httpx2.AsyncClient(transport=breaks.Line(asked.way))
        desk.claude = AsyncAnthropic(http_client=line, max_retries=0)
    if asked.down:
        line = httpx2.AsyncClient(transport=outage.Outage(asked.down))
        desk.claude = AsyncAnthropic(http_client=line, max_retries=0)
    if asked.stream:
        settings.STREAM = True
        stream.show = screen.show
    return {"id": f"ask-{datetime.fromtimestamp(clock.now()):%m%d-%H%M%S}",
            "at": 11 * 60, "booking": asked.booking, "owner": known["owner"],
            "sender": "guest", "text": asked.text}


async def main():
    asked = read_command_line()
    whole_case.start_if_watched()
    message = set_up(asked)
    who = "stand-in" if asked.standin else settings.MODEL
    print(f"Night of {settings.TODAY}, booking {asked.booking}, {who}\n")
    case = await desk.handle(message)
    if case["small"] or not asked.stream:
        screen.show(case["answer"])
    print("\n")
    for one in case["trouble"][:5]:
        print(" · ".join(f"{name} {value}" for name, value in one.items()))
    price = "free" if asked.standin else f"{casebook.cents(case):.1f} cents"
    print(f"{who}, case {case['id']}: {len(case['calls'])} requests, "
          f"{case['seconds']:.1f} seconds, {price}")


if __name__ == "__main__":
    asyncio.run(main())
