"""What became of a case: did the guest get help, or only a polite answer?

Every call can succeed, and the family still has no home. So we look at the tools that
change something: did the last try of each of them work?
"""
import json

import tracing

CHANGING = {"move_guest", "refund", "send_door_code"}


def results(case):
    """Tool name and result, in their order, from the last request of the case."""
    names = {}
    for call in case["calls"]:
        for block in call["reply"]["content"]:
            if block["type"] == "tool_use":
                names[block["id"]] = block["name"]
    talk = case["calls"][-1]["request"]["messages"] if case["calls"] else []
    for turn in talk:
        if turn["role"] == "user" and isinstance(turn["content"], list):
            for block in turn["content"]:
                yield names[block["tool_use_id"]], block["content"]


def result_of(case):
    """helped, small answer, cut or refusal as the last reply says, or unfinished."""
    if case.get("small"):
        return "small answer"
    if case["calls"][-1]["stop_reason"] != "end_turn":
        return case["calls"][-1]["stop_reason"]
    last = {}
    for name, result in results(case):
        if name in CHANGING:
            last[name] = result.startswith("{") and "error" in json.loads(result)
    return "unfinished" if any(last.values()) else "helped"


def mark(span, case):
    """The whole case failed when the guest was not helped, whatever the calls say."""
    result = result_of(case)
    span.set_attribute("desk.result", result)
    if result != "helped":
        tracing.failed(span, result)
