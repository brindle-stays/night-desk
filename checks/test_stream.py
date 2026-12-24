"""What becomes of an answer that breaks off."""
import json

import httpx2
from anthropic import AsyncAnthropic

import failures
import fast_time
import standin_play
import stream

EVENTS = {"content-type": "text/event-stream"}
REQUEST = {"model": "claude-sonnet-5-5", "max_tokens": 100,
           "messages": [{"role": "user", "content": "Help."}]}


class Broken(httpx2.AsyncByteStream):
    """Some events, and then the line drops."""

    def __init__(self, lines):
        self.lines = lines

    async def __aiter__(self):
        for line in self.lines:
            yield line.encode()
        raise httpx2.ReadError("the line dropped")


def read(*faults):
    """The reply of `whole_reply`, and the requests that it took."""
    left, asked = list(faults), []

    def answer(request):
        asked.append(json.loads(request.content))
        fault = left.pop(0)
        parts = standin_play.events(asked[-1], fault)
        lines = [f"event: {part['type']}\ndata: {json.dumps(part)}\n\n"
                 for part in parts if part]
        if fault == "broken-tool":
            return httpx2.Response(200, stream=Broken(lines), headers=EVENTS)
        return httpx2.Response(200, text="".join(lines), headers=EVENTS)

    client = httpx2.AsyncClient(transport=httpx2.MockTransport(answer))
    claude = AsyncAnthropic(api_key="check", max_retries=0, http_client=client)
    return fast_time.run(stream.whole_reply(claude, REQUEST)), asked


def test_half_a_text_is_continued():
    whole, _ = read("fine")
    mended, asked = read("broken-text", "fine")
    assert len(asked) == 2 and "<sent>" in asked[1]["messages"][-1]["content"]
    assert mended.content[0].text == whole.content[0].text


def test_only_whole_sentences_are_kept():
    assert stream.whole_sentences("You are safe. The code is 48") == "You are safe."
    assert stream.whole_sentences("The code is 48") == ""


def test_half_a_tool_call_is_thrown_away():
    try:
        read("broken-tool", "fine")
    except failures.ERRORS:
        return  # retry.py sends the whole request again
    raise AssertionError("half a tool call was kept")


def test_the_marks_and_the_notes_are_not_shown():
    shown, before = [], stream.show
    stream.show = shown.append
    read("broken-text", "fine")
    stream.show = before
    text = "".join(shown)
    assert text.startswith("Hello") and text.rstrip().endswith("in your app.")
    assert "<" not in text and "broke off" in text
