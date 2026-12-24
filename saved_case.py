"""Nora's case of 24 December 2026 again, and free: python trace_case.py --saved

Claude's answers are played from a file, each after the seconds it took that night.
Everything else is done anew: the tools, the home finder, and every span.
"""
import json

import httpx2

import clock
import settings

FILE = settings.FOLDER / "saved" / "traced-nora.json"


class SavedAnswers(httpx2.AsyncBaseTransport):
    """In place of the line to Claude: the next answer of this model."""

    def __init__(self):
        saved = json.loads(FILE.read_text(encoding="utf-8"))
        self.day, self.answers = saved["day"], saved["answers"]

    async def handle_async_request(self, request):
        model = json.loads(request.content)["model"]
        mine = next(one for one in self.answers if one["reply"]["model"].startswith(model))
        self.answers.remove(mine)
        await clock.pause(mine["ms"] / 1000)
        return httpx2.Response(200, json=mine["reply"], request=request,
                               headers={"request-id": mine["request_id"]})
