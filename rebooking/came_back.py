"""What came back with the conversation: python rebooking/came_back.py

It reads the conversation of the last night from this computer's disk, up to the place
where the process died. Claude isn't asked, so it is free.
"""
import textwrap

import desk_folder  # noqa: F401
from claude_agent_sdk import get_session_messages

from rebooking import events


def blocks(session):
    """Every tool call and every answer to one, in the order in which they came."""
    for message in get_session_messages(session):
        content = message.message["content"]
        if not isinstance(content, str):
            yield from content


def words(answer):
    """The text of a tool's answer, whichever way it is packed."""
    content = answer["content"]
    return content if isinstance(content, str) else content[0]["text"]


def main():
    asked = {}
    for block in blocks(events.last("session")["session"]):
        if block["type"] == "tool_use":
            asked[block["id"]] = block["name"].split("__")[-1]
        if block["type"] == "tool_result":
            step, text = asked[block["tool_use_id"]], words(block)
            if "interrupted" in text:
                print(f"\n{step}:")
                print(textwrap.fill(text, 84, initial_indent="  ",
                                    subsequent_indent="  "))
                return
            short = text if len(text) < 60 else f"{len(text):,} letters"
            print(f"{step:<17} {short}")


if __name__ == "__main__":
    main()
