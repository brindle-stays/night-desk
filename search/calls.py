"""Send a request to Claude, and keep the bill of this run."""
from anthropic import AsyncAnthropic

import clock
import prices
import settings

ROOM = 2_000  # tokens for one reply; what Claude thinks before it writes counts too
claude = AsyncAnthropic()
bill = {"requests": 0, "tokens": 0, "from_cache": 0, "seconds": 0.0, "cents": 0.0}


async def send(system, messages, **more):
    """One request, one reply. What it cost goes on the bill."""
    start = clock.now()
    request = {"model": settings.MODEL, "max_tokens": ROOM,
               "thinking": settings.THINKING, "system": system, "messages": messages}
    reply = await claude.messages.create(**request | more)
    usage = reply.usage.to_dict()
    bill["requests"] += 1
    bill["tokens"] += prices.tokens_in(usage)
    bill["from_cache"] += usage["cache_read_input_tokens"] or 0
    bill["seconds"] += clock.now() - start
    bill["cents"] += prices.cents(reply.model, usage)
    return reply


def bill_line():
    """The last line that every script prints."""
    times = "request" if bill["requests"] == 1 else "requests"
    return (f"{bill['requests']} {times}, {bill['tokens']:,} tokens in "
            f"({bill['from_cache']:,} from the cache), "
            f"{bill['seconds']:.1f} seconds, {bill['cents']:.2f} cents")
