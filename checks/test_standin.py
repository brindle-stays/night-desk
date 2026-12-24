"""Every fault, through the real SDK. python checks/test_standin.py prints a table."""
import asyncio
import sys
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread

sys.path.insert(0, str(Path(__file__).parent.parent))

import anthropic  # noqa: E402

import failures  # noqa: E402
import settings  # noqa: E402
import standin  # noqa: E402
import stream  # noqa: E402

# fault: HTTP status, class of the exception, what failures.py says
EXPECTED = {
    "limit": (429, "RateLimitError", "limit"),
    "growth": (429, "RampLimitExceededError", "growth"),
    "money": (429, "EnforcedSpendLimitReachedError", "money"),
    "overload": (529, "OverloadedError", "overload"),
    "error": (500, "InternalServerError", "server error"),
    "refusal": (200, "none", "refusal"),
    "cut": (200, "none", "cut answer"),
    "full": (200, "none", "full window"),
    "fine": (200, "none", None),
    "broken-text": (200, "APIStatusError", "overload"),
    "broken-tool": (200, "APIConnectionError", "no connection"),
}
REQUEST = {"model": settings.MODEL, "max_tokens": 100,
           "messages": [{"role": "user", "content": "Help."}]}


async def ask(claude, fault):
    """What the SDK makes of one fault."""
    standin.StandIn.fault = fault
    try:
        if fault.startswith("broken"):
            seen = {"text": "", "tool": False, "shown": 0}
            reply = await stream._read(claude, REQUEST, seen)
        else:
            reply = await claude.messages.create(**REQUEST)
    except failures.ERRORS as error:
        status = getattr(error, "status_code", 200)
        return status, type(error).__name__, failures.of_error(error)
    return 200, "none", failures.of_reply(reply)


async def ask_all(port):
    address = f"http://localhost:{port}"
    async with anthropic.AsyncAnthropic(
            api_key="x", base_url=address, max_retries=0) as claude:
        return {fault: await ask(claude, fault) for fault in EXPECTED}


def seen():
    """The stand-in runs for a moment, on a port that is free."""
    standin.print = lambda *_, **__: None  # it has nothing to tell us here
    server = ThreadingHTTPServer(("localhost", 0), standin.StandIn)
    Thread(target=server.serve_forever, args=(0.05,), daemon=True).start()
    found = asyncio.run(ask_all(server.server_port))
    server.shutdown()
    return found


def test_the_sdk_raises_what_the_real_api_raises():
    """The two narrow classes are rate limit errors, too: ask for them first."""
    assert seen() == EXPECTED
    for narrow in ("RampLimitExceededError", "EnforcedSpendLimitReachedError"):
        assert issubclass(getattr(anthropic, narrow), anthropic.RateLimitError)


if __name__ == "__main__":
    for name, (code, error_class, kind) in seen().items():
        print(f"stand-in  {name:<12} {code}  {error_class:<31} {kind or 'all is well'}")
