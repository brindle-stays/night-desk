"""The faults of the stand-in, in the shape in which the Claude API sends them."""
LETTER = (
    "<answer>Hello, this is the stand-in and not Claude. Your road is closed tonight. "
    "You can sleep at Orchard Lodge in Orchard Vale. It is 11 miles away and has no "
    "steps. The door code is in your app.</answer>"
)
SPENT = (
    "You have reached your API usage limits: your organization has crossed its monthly "
    "API usage threshold, set based on your organization's API tier. You will regain "
    "access on 2027-03-01 at 00:00 UTC."
)
LIMIT = "This request would exceed your organization's rate limit of {limit:,} {meter}."
GROWTH = (
    "This request would exceed your organization's ramp limit: your usage has grown "
    "too quickly. Increase your traffic gradually."
)
METERS = {
    "anthropic-ratelimit-requests-limit": 4_000,
    "anthropic-ratelimit-requests-remaining": 3_990,
    "anthropic-ratelimit-input-tokens-limit": 2_000_000,
    "anthropic-ratelimit-input-tokens-remaining": 1_900_000,
    "anthropic-ratelimit-output-tokens-limit": 400_000,
    "anthropic-ratelimit-output-tokens-remaining": 390_000,
}
TOOL = {"type": "tool_use", "id": "toolu_standin_1", "name": "refund",
        "input": {"booking": "BR-4471", "dollars": 180, "reason": "Lost night"}}

# fault: status, error type, message, error code, seconds to wait
ERRORS = {
    "limit": (429, "rate_limit_error",
              LIMIT.format(limit=2_000_000, meter="input tokens per minute"), None, 3),
    "growth": (429, "rate_limit_error", GROWTH, "ramp_limit_exceeded", 5),
    "money": (429, "rate_limit_error", SPENT, "enforced_spend_limit_reached", None),
    "overload": (529, "overloaded_error", "Overloaded", None, None),
    "error": (500, "api_error", "Internal server error", None, None),
}
# fault: stop reason, how much of the letter arrives
STOPS = {
    "refusal": ("refusal", 0),
    "cut": ("max_tokens", 0.5),
    "full": ("model_context_window_exceeded", 0.5),
    "fine": ("end_turn", 1),
}
FAULTS = [*ERRORS, *STOPS, "broken-text", "broken-tool"]  # the last two: --stream only


def error(kind, message, code, request_id):
    """The body of a failed call."""
    inside = {"type": kind, "message": message}
    if code:
        inside["details"] = {"error_code": code}
    return {"type": "error", "error": inside, "request_id": request_id}


def reply(model, content, stop_reason, usage, number=1):
    """The body of a call that worked, or that looks as if it had."""
    refused = {"type": "refusal", "category": "bio", "explanation": None}
    return {
        "id": f"msg_standin_{number:06}", "type": "message", "role": "assistant",
        "model": model, "content": content, "stop_reason": stop_reason,
        "stop_sequence": None,
        "stop_details": refused if stop_reason == "refusal" else None,
        "usage": usage,
    }


def usage(uncached, written, read, output):
    return {"input_tokens": uncached, "cache_creation_input_tokens": written,
            "cache_read_input_tokens": read, "output_tokens": output}
