"""The lock in front of every refund. It runs before the tool, every time."""
from claude_agent_sdk import HookMatcher

import bookings
from rebooking import card, events

ALONE = 200     # dollars for one booking; above that a person decides
time = "22:40"  # the time on the wall when the lock is asked


async def gate(call, tool_use_id, context):
    """Asked again, with the same call, when a waiting case goes on."""
    values, asked = call["tool_input"], card.read()
    paid = sum(one["dollars"] for one in bookings.card(values["booking"])["refunds"])
    if paid + values["dollars"] <= ALONE:
        return _say("allow")
    if not asked or asked["values"] != values:
        card.ask(values)
        events.add("asked", question=card.read()["question"])
        return _say("defer")
    if asked["answer"] == "yes":
        return _say("allow")
    if asked["answer"] == "no":
        return _say("deny", f"{asked['by']} said no. This is final: don't try again.")
    if card.is_late(time):
        return _say("deny", f"Nobody answered by {asked['until']}, so it is a no. "
                            "This is final: don't try again.")
    return _say("defer")  # still waiting


def _say(word, why=""):
    return {"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": word, "permissionDecisionReason": why}}


# A lock that breaks stays shut.
LOCK = {"PreToolUse": [
    HookMatcher(matcher="mcp__desk__refund", hooks=[gate], on_failure="block")]}
