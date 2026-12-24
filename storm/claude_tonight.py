"""Claude in the storm night: a stand-in inside the program, below the real SDK.

The desk builds its requests and the SDK sends them. They end here and not in the
network: with meters, a stretch of overload, some refusals and some long answers.
"""
import json
import math
import random

import httpx2

import clock
import standin_replies as says
from storm.cache import Cache
from storm.meters import headers, of_tier
from storm.trouble import with_trouble

OVERLOAD = 17 * 60, 21 * 60, 0.9  # from 22:17 to 22:21, nine of ten calls
SLOWER = 1  # who_waits.py plays an evening with slow answers


class ClaudeTonight(httpx2.AsyncBaseTransport):
    """One request in, one reply out, on the clock of the replay."""

    def __init__(self, script, characters_per_token, tier):
        self.script, self.tier = script, tier
        self.count = lambda text: math.ceil(len(text) / characters_per_token)
        self.dice = random.Random(2102)
        self.rows, self.cache = {}, Cache()  # each model has meters of its own
        self.calls = 0

    async def handle_async_request(self, request):
        self.calls += 1
        asked = json.loads(request.content)
        if asked["model"] not in self.rows:
            self.rows[asked["model"]] = of_tier(self.tier)
        meters = self.rows[asked["model"]]
        start, end, share = OVERLOAD
        if start <= clock.now() < end and self.dice.random() < share:
            return self._error("overload", meters)
        plain, written, read, keys = self.cache.split(asked, self.count)
        needs = {"requests": 1, "input tokens": plain + written, "output tokens": 1}
        for name, amount in needs.items():
            wait = meters[name].seconds_until(amount)
            if wait:
                return self._error("limit", meters, meters[name], wait)
        for name, amount in needs.items():
            meters[name].take(amount)
        return await self._reply(asked, meters, (plain, written, read), keys)

    async def _reply(self, asked, meters, tokens, keys):
        step = with_trouble(self.script.next_reply(asked), asked)
        seconds = step["ms"] / 1000 * (0.7 + 0.8 * self.dice.random()) * SLOWER
        await clock.pause(seconds * 0.4)  # the first word
        self.cache.keep(keys)
        await clock.pause(seconds * 0.6)
        meters["output tokens"].refill()
        meters["output tokens"].take(step["output"])
        used = says.usage(*tokens, step["output"])
        body = says.reply(asked["model"], step["content"], step["stop_reason"], used,
                          self.calls)
        return self._answer(200, body, headers(meters))

    def _error(self, fault, meters, meter=None, wait=None):
        status, kind, words, code, _ = says.ERRORS[fault]
        if meter:
            name = f"{meter.name} per minute"
            words = says.LIMIT.format(limit=meter.limit, meter=name)
        more = {"retry-after": str(wait)} if wait else {}
        body = says.error(kind, words, code, f"req_replay_{self.calls:06}")
        return self._answer(status, body, headers(meters) | more)

    def _answer(self, status, body, lines):
        lines = lines | {"content-type": "application/json",
                         "request-id": f"req_replay_{self.calls:06}"}
        return httpx2.Response(status, headers=lines, content=json.dumps(body).encode())
