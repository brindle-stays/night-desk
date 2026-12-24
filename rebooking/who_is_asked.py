"""Two places for the same check: python rebooking/who_is_asked.py callback

callback         our callback says no to every refund
callback --rule  the same, and a rule allows the tools of the desk
script --rule    the no comes from a script before the tool, and the rule stays
"""
import argparse
import asyncio
import textwrap
import warnings

import desk_folder  # noqa: F401

from claude_agent_sdk import HookMatcher, PermissionResultDeny

from rebooking import agent, hands, night

NO = "A person has to decide this one. Don't try again."
MONEY = "mcp__desk__refund"
said = {"the script before the tool": "not there", "the callback": "not asked",
        "the refund": "$0"}


async def callback(tool, values, context):
    """The loop calls this when nothing before it has decided."""
    said["the callback"] = "asked, and it said no"
    return PermissionResultDeny(message=NO)


async def script(call, tool_use_id, context):
    said["the script before the tool"] = "asked, and it said no"
    return {"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny", "permissionDecisionReason": NO}}


async def pay(name, values):
    """No money moves here: we only note that the tool was really started."""
    said["the refund"] = f"${values['dollars']}, and no person has seen it"
    return "Paid."


async def order():
    """With a callback, the SDK wants the message as a stream."""
    yield {"type": "user", "message": {
        "role": "user", "content": "Call refund once: BR-4471, 240 dollars, storm."}}


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("check", choices=["callback", "script"])
    parser.add_argument("--rule", action="store_true", help="allow the desk's tools")
    asked = parser.parse_args()
    night.in_memory()
    hooks = {"PreToolUse": [HookMatcher(matcher=MONEY, hooks=[script])]}
    with warnings.catch_warnings(record=True) as warned:
        warnings.simplefilter("always")
        await agent.run(order(), agent.options(
            "You are the Night Desk.", model="claude-haiku-5-5", max_turns=4,
            mcp_servers={"desk": hands.server(("refund",), pay)},
            allowed_tools=["mcp__desk"] if asked.rule else [],
            can_use_tool=callback, hooks=hooks if asked.check == "script" else None))
    print(f"a rule allows the tool       {'yes' if asked.rule else 'no'}")
    for who, what in said.items():
        print(f"{who:<28} {what}")
    for one in warned[:1]:
        first = str(one.message).split(". ")[0]
        print("\n" + textwrap.fill(f"The Agent SDK warns: {first}.", 86))


if __name__ == "__main__":
    asyncio.run(main())
