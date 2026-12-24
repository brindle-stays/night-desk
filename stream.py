"""Show an answer while it is written, and save what can be saved when it breaks off.

Once the words have begun, nobody tries again for us: the SDK doesn't.
"""
import anthropic
from anthropic.types import Message

import failures
import limits

SILENCE = 30  # seconds without a sign of life: then the line counts as dead
GO_ON = (
    "Your answer broke off. This much has reached the guest:\n<sent>{part}</sent>\n\n"
    "Write only what comes next, starting with the next sentence. Repeat nothing and "
    "add no introduction."
)


def show(text):
    """ask.py --stream prints the words here as they come."""


async def whole_reply(claude, request):
    """One complete reply, word by word."""
    seen = {"text": "", "tool": False, "shown": 0}
    try:
        return await _read(claude, request, seen)
    except failures.ERRORS:
        part = whole_sentences(seen["text"])
        if seen["tool"] or not for_the_guest(part):
            raise  # nothing to keep: retry.py sends the whole request again
    return await go_on(claude, request, part)


async def go_on(claude, request, part):
    """Ask only for what comes after the part that has arrived."""
    show("\n[broke off: going on after the last whole sentence]\n")
    message = {"role": "user", "content": GO_ON.format(part=part)}
    longer = request | {"messages": [*request["messages"], message]}
    seen = {"text": "<answer>", "tool": False, "shown": 0}  # we are in the middle
    return _join(part, await _read(claude, longer, seen))


async def _read(claude, request, seen):
    """Follow one stream to its end, and note what has arrived so far."""
    wait = anthropic.Timeout(600, read=SILENCE)
    async with claude.messages.stream(**request, timeout=wait) as stream:
        limits.note(stream.response.headers)
        async for event in stream:
            if event.type == "text":
                seen["text"] += event.text
                words = for_the_guest(seen["text"])
                show(words[seen["shown"]:])
                seen["shown"] = len(words)
            elif event.type == "content_block_start":
                seen["tool"] |= event.content_block.type == "tool_use"
        reply = await stream.get_final_message()
        reply._request_id = stream.request_id
        return reply


def for_the_guest(text):
    """The words of the answer. Claude's notes for itself are never shown."""
    return text.partition("<answer>")[2].partition("<")[0].lstrip()


def whole_sentences(text):
    """Cut back to the last full stop: a clean place to go on."""
    end = max(text.rfind(mark) for mark in (". ", "? ", "! ", ".\n"))
    return text[:end + 1]


def _join(part, rest):
    """One reply again, as if nothing had happened."""
    said = "".join(block.text for block in rest.content if block.type == "text")
    others = [block.to_dict() for block in rest.content if block.type != "text"]
    text = {"type": "text", "text": f"{part} {said.lstrip()}"}
    whole = Message.model_validate(rest.to_dict() | {"content": [text, *others]})
    whole._request_id = rest._request_id
    return whole
