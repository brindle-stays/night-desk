"""Turn the 30 real cases into recorded replies that fit any guest of the storm.

Booking, homes and names become blanks. Tokens, times and tools stay as they were.
"""
import json

KEPT = ("type", "name", "input", "text")
COUNTED = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")


def record(cases):
    """The replies of every case, sorted by the kind of the message."""
    scripts = {}
    for case in cases:
        if case.get("calls"):
            message = case["message"]
            kind = message["kind"] + (" again" if message["again"] else "")
            scripts.setdefault(kind, []).append(_script(case))
    return {"characters_per_token": _characters_per_token(cases), "scripts": scripts}


def _script(case):
    talk = case["calls"][-1]["request"]["messages"]
    results = [block["content"] for turn in talk if turn["role"] == "user"
               for block in turn["content"] if isinstance(block, dict)]
    blanks = _blanks(case["message"]["booking"], [r for r in results if r[0] == "{"])
    steps = []
    for number, call in enumerate(case["calls"]):
        if _failed_move(talk, number):
            continue  # the replay finds out by itself which homes are taken
        text = json.dumps([{key: block[key] for key in KEPT if key in block}
                           for block in call["reply"]["content"]
                           if block["type"] != "thinking"])
        for old, blank in blanks:
            text = text.replace(old, blank)
        steps.append({"content": json.loads(text), "stop_reason": call["stop_reason"],
                      "output": call["usage"]["output_tokens"], "ms": call["ms"]})
    return steps


def _blanks(booking, results):
    """What has to be replaced, the longest first."""
    results = [json.loads(result) for result in results]
    card = next(result for result in results if "guest" in result)
    found = [home["home"] for r in results for home in r.get("homes", [])]
    found = list(dict.fromkeys(found))
    blanks = [(booking, "[booking]"), (card["home"], "[home]"),
              (card["guest"], "[guest]"), (card["guest"].split()[0], "[first name]"),
              (card["owner_email"], "[owner email]"), (card["door_code"], "[code]"),
              (f"sleeps {card['party']}", "[sleeps]")]
    blanks += [(name, f"[found {number}]") for number, name in enumerate(found)]
    return sorted(blanks, key=lambda pair: -len(pair[0]))


def _failed_move(talk, number):
    """Was the answer to this reply "not free tonight"?"""
    after = talk[2 * number + 2:2 * number + 3]
    return bool(after) and "is not free tonight" in json.dumps(after)


def _characters_per_token(cases):
    """Measured on the last request of each case, for counting in the replay."""
    characters = tokens = 0
    for case in cases:
        if case.get("calls"):
            last = case["calls"][-1]
            request, usage = last["request"], last["usage"]
            system = request["system"]
            if not isinstance(system, str):
                system = system[0]["text"]
            characters += len(system) + sum(
                len(json.dumps(request[part])) for part in ("tools", "messages"))
            tokens += sum(usage[name] or 0 for name in COUNTED)
    return characters / tokens
