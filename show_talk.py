"""Print what went along with one request: python show_talk.py last 2"""
import sys

import casebook
from search.tool import as_text


def show_talk(case, number):
    """One line for each message that this request carried."""
    talk = case["calls"][number - 1]["request"]["messages"]
    print(f"Case {case['id']}, request {number} carries {len(talk)} "
          f"message{'s' if len(talk) > 1 else ''}")
    for place, message in enumerate(talk, start=1):
        print(f"{place:>2}  {message['role']:<9}  {short(message['content'])}")


def short(content):
    """The start of a text or a tool result, or the names of the tools asked for."""
    if isinstance(content, str):
        return cut(content)
    names = [block["name"] for block in content if block["type"] == "tool_use"]
    if names:
        many = f" x{len(names)}" if len(names) > 1 else ""
        return f"asks for {', '.join(dict.fromkeys(names))}{many}"
    return cut("result: " + " ".join(as_text(block["content"]) for block in content))


def cut(text, room=62):
    """All on one line, and no longer than the screen."""
    line = " ".join(text.split())
    return line if len(line) <= room else line[:room - 4].rstrip() + " ..."


if __name__ == "__main__":
    show_talk(casebook.load(sys.argv[1]), int(sys.argv[2]))
