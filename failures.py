"""Name the failure before you act on it.

A failed call comes in one of two ways: as an exception, or as a reply that looks
like a success and can't be used. No error handler sees the second kind.
"""
import anthropic
import httpx2  # the HTTP library of the SDK

# Does this kind pass by itself? Only then it helps to send the same thing again.
PASSES = {
    "limit": True,           # we asked for too much in this minute
    "growth": True,          # our traffic grew too fast
    "overload": True,        # Claude is too busy, for everybody
    "server error": True,
    "no connection": True,
    "money": False,          # the month's money is gone
    "our mistake": False,    # the request itself is wrong
    "refusal": False,        # Claude declined, and usually will again
    "cut answer": False,     # no room left for the reply: the same cut again
    "full window": False,    # the talk is too long for the model
}

CODES = {"enforced_spend_limit_reached": "money", "ramp_limit_exceeded": "growth"}
TYPES = {
    "rate_limit_error": "limit",
    "overloaded_error": "overload",
    "api_error": "server error",
    "timeout_error": "server error",
}
STOPS = {
    "refusal": "refusal",
    "max_tokens": "cut answer",
    "model_context_window_exceeded": "full window",
}
# A stream that goes dead: this SDK raises the first, the docs also name the second.
ERRORS = (anthropic.APIError, httpx2.TransportError)


class Failed(Exception):
    """A call that failed for good, with the name of its kind."""

    def __init__(self, kind):
        super().__init__(kind)
        self.kind = kind


def of_error(error):
    """The kind of an exception. The code is narrower than the type: ask it first."""
    if isinstance(error, anthropic.APIStatusError):
        return CODES.get(error.error_code) or TYPES.get(error.type, "our mistake")
    return "no connection"


def of_reply(reply):
    """The kind of a reply that can't be used, or None when all is well."""
    return STOPS.get(reply.stop_reason)
