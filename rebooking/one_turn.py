"""The loop of the desk with its real request, where nothing is really changed."""
import json

from anthropic import AsyncAnthropic

import prices
import settings
import tools
from rebooking.hands import LOOKING
from replies import text_of
from tool_list import TOOL_LIST

THINKING = {"claude-sonnet-5-6": {"type": "adaptive"}}  # it has no "between_tools"
claude = AsyncAnthropic()


async def one_turn(model, handbook, talk):
    """From the guest's words to the answer. `usage` belongs to the first request."""
    calls, paid = [], []
    for _ in range(settings.MAX_ROUNDS):
        reply = await claude.messages.create(
            **settings.for_claude(handbook, TOOL_LIST, talk)
            | {"model": model, "max_tokens": 3_000,
               "thinking": THINKING.get(model, settings.THINKING)})
        calls.append(reply.usage.to_dict())
        talk.append({"role": "assistant", "content": reply.content})
        if reply.stop_reason != "tool_use":
            break
        asked = [block for block in reply.content if block.type == "tool_use"]
        paid += [one.input["dollars"] for one in asked if one.name == "refund"]
        talk.append({"role": "user", "content": [await answer(one) for one in asked]})
    return {"usage": calls[0], "cents": prices.cents(model, calls[0]), "paid": paid,
            "all_cents": sum(prices.cents(model, one) for one in calls),
            "text": text_of(reply)}


async def answer(asked):
    """Looking is real. What would change something is only written down."""
    if asked.name in LOOKING:
        result = await tools.run(asked.name, asked.input)
    else:
        result = json.dumps({"done": asked.name} | asked.input)
    return {"type": "tool_result", "tool_use_id": asked.id, "content": result}
