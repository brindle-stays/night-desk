"""One kind of message on a fixed path: Claude only names it, code does the rest.

python rebooking/fixed_path.py      18 messages of the storm; --saved for the last run
"""
import argparse
import asyncio
import json

import desk_folder  # noqa: F401
from anthropic import AsyncAnthropic

import bookings
import clock
import database
import prices
import settings
import tools
from rebooking import night, saved

SYSTEM = """Name the kind of this message.
own door code: The guest asks for the code of the home on this booking.
something else: Anything more, or the code of another booking."""
FORM = {"type": "json_schema", "schema": {
    "type": "object", "required": ["kind"], "additionalProperties": False,
    "properties": {"kind": {"enum": ["own door code", "something else"]}}}}
# Ten messages that belong on the path, and eight that don't.
SOME = {"door code": 10, "not their code": 4, "heating or power": 2, "late arrival": 2}
SENT = ("Hello {name}, the door code of {home} is in your app now, on the page of your "
        "booking, at the top.")
claude = AsyncAnthropic()


async def answer(message):
    """The answer, or None: then the agent takes over."""
    kind, cents = await name_it(message)
    card = bookings.card(message["booking"])
    if kind != "own door code" or "open" not in card["road_news"].split(".")[0]:
        return None, cents
    await tools.send_door_code(message["booking"])
    return SENT.format(name=card["guest"].split()[0], home=card["home"]), cents


async def name_it(message):
    """The only step that needs a model, and a small one is enough."""
    reply = await claude.messages.create(
        model=settings.SECOND_MODEL, max_tokens=50, thinking={"type": "disabled"},
        system=SYSTEM, output_config={"format": FORM},
        messages=[{"role": "user", "content": message["text"]}])
    cents = prices.cents(settings.SECOND_MODEL, reply.usage.to_dict())
    return json.loads(reply.content[0].text)["kind"], cents


async def play(message):
    start = clock.now()
    text, cents = await answer(message)
    sent = database.rows("SELECT code_sent FROM bookings WHERE id = ?",
                         message["booking"])[0]["code_sent"]
    return {"kind": message["kind"], "text": text, "cents": cents, "sent": sent,
            "seconds": clock.now() - start}


async def main():
    asked = saved.command_line(argparse.ArgumentParser())
    settings.MODEL = settings.SECOND_MODEL
    night.in_memory()
    rows = await saved.rows("fixed_path", asked, [
        lambda one=one: play(one) for one in night.storm(SOME)])
    for kind in dict.fromkeys(row["kind"] for row in rows):
        mine = [row for row in rows if row["kind"] == kind]
        done = [row for row in mine if row["text"]]
        cents, seconds = (sum(row[what] for row in mine) / len(mine)
                          for what in ("cents", "seconds"))
        print(f"{kind:<17} on the path: {len(done):>2} of {len(mine):<3} to the agent: "
              f"{len(mine) - len(done):>2}   {cents:.3f} cents, {seconds:.1f} s each")


if __name__ == "__main__":
    asyncio.run(main())
