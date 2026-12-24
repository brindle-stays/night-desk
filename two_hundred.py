"""200 short questions to real Claude, and a report: python two_hundred.py

About 2 cents. `--saved` shows the saved run again; letters.py opens its letters.
"""
import asyncio
import json
import sys
from datetime import date

from anthropic import AsyncAnthropic

import clock
import prices
import promise
import settings

MODEL = "claude-haiku-5-5"
ROOM = 1_000     # tokens for one answer (the desk uses 1_000)
AT_ONCE = 20
FILE = settings.FOLDER / "saved" / f"two_hundred_{ROOM}.json"
ORDER = ("You are the Night Desk of a company that rents out vacation homes. Answer "
         "the guest kindly in two to four sentences. Tell them what to do first.")


def questions():
    """The first 200 messages that guests wrote in the storm."""
    with open(settings.FOLDER / "storm" / "friday.jsonl", encoding="utf-8") as file:
        storm = [json.loads(line) for line in file]
    return [one for one in storm if one["sender"] == "guest"][:200]


async def ask(claude, places, guest):
    """One request, and what the report needs from its reply."""
    async with places:
        start = clock.now()
        raw = await claude.messages.with_raw_response.create(
            model=MODEL, max_tokens=ROOM, system=ORDER, thinking={"type": "disabled"},
            messages=[{"role": "user", "content": guest["text"]}])
        reply = await raw.parse()
        return {"booking": guest["booking"], "guest": guest["text"],
                "status": raw.status_code, "stop": reply.stop_reason,
                "seconds": round(clock.now() - start, 2),
                "cents": prices.cents(MODEL, reply.usage.to_dict()),
                "letter": reply.content[0].text if reply.content else ""}


async def ask_all():
    claude, places = AsyncAnthropic(), asyncio.Semaphore(AT_ONCE)
    return await asyncio.gather(*(ask(claude, places, one) for one in questions()))


def report(run):
    answers = run["answers"]
    many, cents = len(answers), sum(one["cents"] for one in answers)
    fine = sum(one["status"] == 200 for one in answers)
    good = sum(promise.kept(one) for one in answers)
    print(f"{run['about']}: {many} questions, room for {ROOM:,} tokens, {cents:.2f} cents")
    print(f"calls that succeeded   {fine} of {many}   {fine / many:.1%}")
    print(f"good answers           {good} of {many}   {good / many:.1%}")


def main():
    if "--saved" in sys.argv:
        run = json.loads(FILE.read_text(encoding="utf-8"))
        return report(run | {"about": f"saved {run['about']}"})
    run = {"about": f"run of {date.today()}", "answers": asyncio.run(ask_all())}
    FILE.write_text(json.dumps(run, indent=1), encoding="utf-8")
    report(run)


if __name__ == "__main__":
    main()
