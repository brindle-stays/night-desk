"""A clock at the top of the prompt, and what it does to the cache.

python break_cache.py          the clock stands in the handbook, and moves on
python break_cache.py --moved  the clock stands in the guest's message, at the end
"""
import asyncio
import sys
from datetime import datetime

from anthropic import AsyncAnthropic

import clock
import desk
import prices
import settings
from tool_list import TOOL_LIST

QUESTIONS = ("What do I do first when a guest has no heat?",
             "And when the guest has a baby with them?",
             "And when it is after midnight?")


def request(talk, moved):
    """The same request as the desk sends, with a clock in one of two places."""
    time = f"It is {datetime.fromtimestamp(clock.now()):%H:%M:%S}.\n\n"
    handbook = desk.HANDBOOK if moved else time + desk.HANDBOOK
    if moved:
        last = {"role": "user", "content": time + talk[-1]["content"]}
        talk = [*talk[:-1], last]
    return settings.for_claude(handbook, TOOL_LIST, talk), talk


async def main():
    moved, talk, previous, total = "--moved" in sys.argv, [], None, 0
    claude = AsyncAnthropic()
    print("call  new  stored  read again  cents  what the reply says about the cache")
    for number, question in enumerate(QUESTIONS, start=1):
        talk.append({"role": "user", "content": question})
        asked, talk = request(talk, moved)
        reply = await claude.messages.create(
            **asked, diagnostics={"previous_message_id": previous})
        talk.append({"role": "assistant", "content": reply.content})
        previous, usage = reply.id, reply.usage.to_dict()
        cents = prices.cents(reply.model, usage)
        total += cents
        print(f"{number:>4}  {usage['input_tokens']:>3}  "
              f"{usage['cache_creation_input_tokens']:>6,}  "
              f"{usage['cache_read_input_tokens']:>10,}  {cents:>5.2f}  "
              f"{why(reply) if number > 1 else 'no call before it'}")
    print(f"together {total:.2f} cents")


def why(reply):
    """The first part of the request that differs from the one before."""
    found = reply.to_dict().get("diagnostics") or {}
    reason = found.get("cache_miss_reason")
    if not reason:
        return "nothing changed"
    return f"{reason['type']}, {reason.get('cache_missed_input_tokens', 0):,} tokens"


if __name__ == "__main__":
    asyncio.run(main())
