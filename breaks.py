"""Real Claude, and one break that we order: python ask.py --stream --break answer

answer   the words stop, and an error arrives
silence  the words stop, and nothing arrives at all
call     the line drops while Claude is asking for a tool
"""
import asyncio
import json
import re

import httpx2

HALF_A_WORD = re.compile(r"<answer>.{270,}?[a-z]{3} [a-z]{3}(?=[a-z]{2})", re.DOTALL)
HALF_A_NAME = re.compile(r'move_guest\{.*?"home": "\w{3}')
MIDDLE = {"answer": HALF_A_WORD, "silence": HALF_A_WORD, "call": HALF_A_NAME}
BUSY = {"type": "error", "error": {"type": "overloaded_error", "message": "Overloaded"}}


class Line(httpx2.AsyncHTTPTransport):
    """The way to Claude. It carries every reply, and breaks one of them."""

    def __init__(self, way):
        super().__init__()
        self.way, self.broken, self.requests = way, False, 0

    async def handle_async_request(self, request):
        self.requests += 1
        request.headers["accept-encoding"] = "identity"
        response = await super().handle_async_request(request)
        if not self.broken:
            patience = request.extensions["timeout"]  # how long our side waits
            response.stream = Reply(self, response.stream, patience)
        return response


class Reply(httpx2.AsyncByteStream):
    """The events of one reply, as far as the break."""

    def __init__(self, line, stream, patience):
        self.line, self.stream, self.patience = line, stream, patience
        self.said, self.aclose = "", stream.aclose

    async def __aiter__(self):
        rest = b""
        async for piece in self.stream:
            *events, rest = (rest + piece).split(b"\n\n")
            for event in events:
                last = self._last(json.loads(event.partition(b"data: ")[2]))
                yield last or event + b"\n\n"
                if last:
                    yield await self._break()
        yield rest

    def _last(self, event):
        """The event in which the reply breaks, cut short. None: go on."""
        delta, before = event.get("delta", {}), len(self.said)
        self.said += event.get("content_block", {}).get("name", "")
        self.said += delta.get("text", "") + (delta.get("partial_json") or "")
        cut = MIDDLE[self.line.way].search(self.said)
        if not cut:
            return None
        name = "text" if "text" in delta else "partial_json"
        delta[name] = self.said[before:cut.end()]
        self.said = cut.group()
        return _event(event)

    async def _break(self):
        self.line.broken = True
        if self.line.way == "answer":
            return _event(BUSY)
        if self.line.way == "silence":
            await asyncio.sleep(self.patience["read"])
            raise httpx2.ReadTimeout("nothing came")
        print(f"The line dropped at:  {self.said.replace('{', ' {', 1)}\n")
        raise httpx2.ReadError("the line dropped")


def _event(event):
    return f"event: {event['type']}\ndata: {json.dumps(event)}\n\n".encode()
