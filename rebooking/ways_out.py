"""The window fills. Then there are three ways out: clear, summarize, start fresh.

Each function returns the next talk and the settings that belong to it. MODEL and TOOLS
are the same everywhere, so that the cache can be read again.
"""
import anthropic

import prices
import settings
from rebooking.long_case import FACTS
from tool_list import TOOL_LIST

ROOM = 60_000  # our own limit for one case. The model could hold a million tokens
SUMMARY = "compact-2026-09-04"
CLEAR = "context-management-2025-06-27"
SYSTEM = "You are the Night Desk of Brindle Stays."
PAGE = ("Write the page for the colleague who takes over this case: everything that is "
        "still needed tonight, on half a page. Don't use a tool.")
CHECK = "\n".join([
    "A check, before we go on. Answer from what you know, without a tool. One line for "
    "each question, with its number. Write 'unknown' if you don't know.",
    *(f"{number}. {question}" for number, question in enumerate(FACTS, 1))])
claude = anthropic.AsyncAnthropic()


async def ask(talk, more=None):
    """One request. The cost counts every step that the server took for it."""
    reply = await claude.beta.messages.create(**{
        "model": settings.MODEL, "max_tokens": 4000, "thinking": settings.THINKING,
        "system": SYSTEM, "tools": TOOL_LIST, "messages": talk} | (more or {}))
    steps = [step.to_dict() for step in reply.usage.iterations or [reply.usage]]
    return reply, sum(prices.cents(settings.MODEL, step) for step in steps)


async def clear(talk):
    """The old tool results go. The last twenty stay."""
    rule = {"type": "clear_tool_uses_20250919",
            "trigger": {"type": "input_tokens", "value": 10_000},
            "keep": {"type": "tool_uses", "value": 20}}
    return talk, {"betas": [CLEAR], "context_management": {"edits": [rule]}}, 0


async def summarize(talk):
    """Claude writes a summary, and it takes the place of the whole talk."""
    reply, cost = await ask(talk, {
        "betas": [SUMMARY], "compaction": {"type": "summarize"}, "max_tokens": 16_000})
    block = [part.to_dict() for part in reply.content]
    return [{"role": "assistant", "content": block}], {"betas": [SUMMARY]}, cost


async def start_fresh(talk):
    """A new talk begins with the page, and with nothing else."""
    reply, cost = await ask([*talk, {"role": "user", "content": PAGE}])
    page = "".join(part.text for part in reply.content if part.type == "text")
    note = f"This case comes from a colleague. The page:\n{page}"
    return [{"role": "user", "content": note},
            {"role": "assistant", "content": "I have read the page."}], {}, cost


async def what_is_left(talk, more):
    """Ask for the five facts, on the side: the question doesn't stay in the talk."""
    reply, cost = await ask([*talk, {"role": "user", "content": CHECK}], more)
    text = "".join(part.text for part in reply.content if part.type == "text")
    return {"tokens": prices.tokens_in(reply.usage.to_dict()), "known": known(text),
            "cents": cost, "text": text}


def known(text):
    """For each question: does the line with its number hold the fact?"""
    lines = [line.lstrip("* ").lower() for line in text.split("\n")]
    return [any(line.startswith(f"{number}.") and word in line and "unknown" not in line
                for line in lines) for number, word in enumerate(FACTS.values(), 1)]
