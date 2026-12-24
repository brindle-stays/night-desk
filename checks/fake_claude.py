"""The real SDK, with replies that are written down in the check."""
import httpx2
from anthropic import AsyncAnthropic

import breaker
import desk
import limits
import retry
import standin_replies as says

MESSAGE = {"id": "check", "at": 0, "booking": "BR-4471", "owner": "Longshore Homes",
           "sender": "guest", "text": "Help."}
HELLO = [{"type": "text", "text": "Hello Nora."}]


def good(content=HELLO, stop_reason="end_turn"):
    """A reply with status 200."""
    used = says.usage(7_000, 0, 0, 100)
    return 200, says.reply("claude-sonnet-5-5", content, stop_reason, used), {}


def bad(fault):
    """One of the errors of the stand-in."""
    status, kind, words, code, wait = says.ERRORS[fault]
    more = {"retry-after": str(wait)} if wait else {}
    return status, says.error(kind, words, code, "req_check"), more


def play(*replies):
    """The desk gets these replies, one after the other. Returns what it asked."""
    left, asked = list(replies), []

    def answer(request):
        asked.append(request)
        status, body, more = left.pop(0)
        more["request-id"] = "req_1"
        return httpx2.Response(status, json=body, headers=more)

    breaker._breakers.clear()  # every check starts with a rested desk
    limits._seen.clear()
    retry.budget = retry.Budget()
    client = httpx2.AsyncClient(transport=httpx2.MockTransport(answer))
    desk.claude = AsyncAnthropic(api_key="check", max_retries=0, http_client=client)
    return asked
