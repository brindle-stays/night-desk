"""An outage that we order: python ask.py --down first   or   --down all

The overload is ours: this file answers "529" for a model that is down. Every other
call goes through to the real Claude.
"""
import json

import httpx2

import settings

BUSY = {"type": "error", "error": {"type": "overloaded_error", "message": "Overloaded"}}


class Outage(httpx2.AsyncHTTPTransport):
    """The way to Claude, closed for the first model or for all of them."""

    def __init__(self, down):
        super().__init__()
        self.down = down

    async def handle_async_request(self, request):
        model = json.loads(request.content)["model"]
        if self.down == "all" or model == settings.MODEL:
            return httpx2.Response(529, json=BUSY, request=request,
                                   headers={"request-id": "req_our_outage"})
        return await super().handle_async_request(request)
