"""The reply of the stand-in: at once, or as a stream of events, whole or broken off."""
import standin_replies as says

BROKEN = {"type": "error",
          "error": {"type": "overloaded_error", "message": "Overloaded"}}


def play(asked, fault):
    """The letter, or the part of it that this fault lets through."""
    stop_reason, share = says.STOPS.get(fault, says.STOPS["fine"])
    words = _not_yet_sent(asked)
    words = words[:int(len(words) * share)]
    content = [{"type": "text", "text": words}] if words else []
    used = says.usage(6_800, 0, 0, round(60 * share))
    return says.reply(asked["model"], content, stop_reason, used)


def _not_yet_sent(asked):
    """A client that goes on after a break sends along what it already has."""
    last = str(asked["messages"][-1]["content"])
    sent = last.partition("<sent>")[2].partition("</sent>")[0]
    return says.LETTER.removeprefix(sent).lstrip()


def events(asked, fault):
    """The events of one reply, in the order of the Claude API."""
    whole = play(asked, "fine" if fault.startswith("broken") else fault)
    start = whole | {"content": [], "stop_reason": None, "stop_details": None}
    yield {"type": "message_start", "message": start}
    yield {"type": "ping"}
    if fault == "broken-tool":
        yield from _half_a_tool_call()
        yield None  # no error event: the connection is simply gone
        return
    for number, block in enumerate(whole["content"]):
        words = block["text"].split(" ")
        if fault == "broken-text":
            words = words[:len(words) // 2]
        yield from _text(number, words)
        if fault == "broken-text":
            yield BROKEN
            return
        yield {"type": "content_block_stop", "index": number}
    end = {key: whole[key] for key in ("stop_reason", "stop_sequence", "stop_details")}
    yield {"type": "message_delta", "delta": end, "usage": whole["usage"]}
    yield {"type": "message_stop"}


def _text(number, words):
    yield {"type": "content_block_start", "index": number,
           "content_block": {"type": "text", "text": ""}}
    for place, word in enumerate(words):
        text = word if place == 0 else " " + word
        yield {"type": "content_block_delta", "index": number,
               "delta": {"type": "text_delta", "text": text}}


def _half_a_tool_call():
    yield {"type": "content_block_start", "index": 0,
           "content_block": says.TOOL | {"input": {}}}
    for piece in ('{"booking": "BR-4471"', ', "dollars": 1'):
        yield {"type": "content_block_delta", "index": 0,
               "delta": {"type": "input_json_delta", "partial_json": piece}}
