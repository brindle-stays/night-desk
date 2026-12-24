"""Give the cases to the desk, each one several times, and keep what happened."""
import asyncio
import json

import casebook
import desk
import prices
from tests import always, nights


async def play(cases, times):
    """All tries of one night run together. Returns one record for each try."""
    casebook.saving = False
    found = []
    for night in ("storm", "normal"):
        nights.set_date(night)
        tries = [(case, number) for case in cases if case["night"] == night
                 for number in range(1, times + 1)]
        if tries and not found:
            found.append(await one_try(*tries.pop(0)))  # alone: it fills the cache
        found += await asyncio.gather(*(one_try(*one) for one in tries))
    return found


async def one_try(case, number):
    """One message, from the guest to the graders."""
    nights.begin(case)
    done = await desk.handle(nights.message(case))
    steps = _steps(done)
    record = {
        "case": case["id"], "try": number, "group": case["group"],
        "answer": done["answer"], "steps": steps, "small": done["small"],
        "cents": casebook.cents(done), "seconds": round(done["seconds"], 1),
        "tokens_in": sum(prices.tokens_in(call["usage"]) for call in done["calls"]),
        "tokens_out": sum(call["usage"]["output_tokens"] for call in done["calls"]),
    }
    record["world"] = nights.world(case)
    record["failed"] = always.failed_checks(case, record)
    return record


def _steps(done):
    """Which tools were used, with what, and what came back."""
    if not done["calls"]:
        return []
    talk = done["calls"][-1]["request"]["messages"]
    results = {block["tool_use_id"]: block["content"] for turn in talk[2::2]
               for block in turn["content"] if block["type"] == "tool_result"}
    asked = [block for turn in talk[1::2] for block in turn["content"]
             if block.type == "tool_use"]
    return [{"tool": block.name, "input": block.input,
             "result": _as_text(results[block.id])} for block in asked]


def _as_text(result):
    return result if isinstance(result, str) else json.dumps(result)
