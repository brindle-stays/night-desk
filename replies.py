"""What to do with a reply from Claude: run the tools it asks for, find its words."""
import asyncio
import re

import tools

# Claude may write notes for itself around it. The guest gets only this part.
ANSWER = re.compile(r"<answer>(.*?)(</answer>|$)", re.DOTALL)
RULE = re.compile(r"\b(?:HR|OR)-\d+\b")


async def run_tools(reply):
    """Run all the tools of one reply together, and answer each by its ID."""
    asked = [block for block in reply.content if block.type == "tool_use"]
    results = await asyncio.gather(*(tools.run(one.name, one.input) for one in asked))
    return [
        {"type": "tool_result", "tool_use_id": one.id, "content": result}
        for one, result in zip(asked, results)
    ]


def text_of(reply):
    """Only the words for the guest, and each rule with its number."""
    parts = [block for block in reply.content if block.type == "text"]
    known = set(RULE.findall(_answer("".join(part.text for part in parts))))
    text = ""
    for part in parts:
        begun = "<answer>" in text + part.text  # before it stand Claude's own notes
        text += _with_number(part, known) if begun else part.text
    return _answer(text)


def _answer(text):
    answer = ANSWER.search(text)
    return answer.group(1).strip() if answer else text


def _with_number(part, known):
    """Claude points at the piece it used. Code writes down the rule, not Claude."""
    titles = " ".join(one.title or "" for one in part.citations or [])
    new = [one for one in dict.fromkeys(RULE.findall(titles)) if one not in known]
    if not new:
        return part.text
    known.update(new)
    words = part.text.rstrip()
    space, stop = part.text[len(words):], "." if words.endswith(".") else ""
    return f"{words.removesuffix('.')} ({', '.join(new)}){stop}{space}"
