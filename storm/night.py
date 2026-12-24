"""The storm hour and one more, played against the desk's own code."""
import asyncio
from collections import Counter

import httpx2
from anthropic import AsyncAnthropic

import booking_system
import casebook
import clock
import database
import desk
import dice
import settings
from project import for_the_desk, read
from storm import score
from storm.claude_tonight import ClaudeTonight
from storm.script import Script

MIDNIGHT = 2 * 60 * 60


def set_the_scene(storm, tier):
    """A copy of the data, seeded dice, and Claude's stand-in below the real SDK."""
    casebook.saving = False
    database.use(database.copy())
    dice.seed(2102)
    booking_system.late_share = 0.2  # in a storm, one in five is late
    recorded = read("replies", settings.VERSION)
    script = Script(recorded, storm)
    claude = ClaudeTonight(script, recorded["characters_per_token"], tier)
    desk.claude = AsyncAnthropic(
        api_key="replay", max_retries=desk.claude.max_retries,
        http_client=httpx2.AsyncClient(transport=claude))
    return claude


async def play(message, log):
    """One message arrives. What the desk does then is up to the desk."""
    arrives = message["at"] + int(message["id"][2:]) % 1000 / 1000  # never two at once
    await clock.pause(arrives)
    entry = message | {"answer": None, "small": None, "failed": None, "whole": False}
    try:
        case = await desk.handle(for_the_desk(message))
        entry |= {"answer": case["answer"], "small": case.get("small"),
                  "whole": score.is_whole(case)}
        entry["stop"] = case["calls"][-1]["stop_reason"] if case["calls"] else None
    except Exception as error:  # version 1 lets every failure through
        entry["failed"] = type(error).__name__
    log.append(entry | {"seconds": round(clock.now() - arrives, 3)})


async def watch(claude, meters):
    """The lowest state of each meter in each minute of the hour."""
    await clock.pause(0.5001)  # between two messages, for the same reason
    for second in range(3_600):
        for meter in claude.rows.get(settings.MODEL, {}).values():
            meter.refill()
            left = meters.setdefault(second // 60, {})
            share = round(max(0, meter.left) / meter.limit, 3)
            left[meter.name] = min(left.get(meter.name, 1), share)
        await clock.pause(1)


async def night(storm, claude):
    log, meters, outside = [], {}, []

    async def at_midnight():
        await clock.pause(MIDNIGHT)
        outside.append(score.still_outside(storm))

    await asyncio.gather(watch(claude, meters), at_midnight(),
                         *(play(message, log) for message in storm))
    log.sort(key=lambda one: one["id"])
    failures = Counter(one["failed"] or one["small"] or one["stop"]
                       for one in log if not one["whole"])
    return score.numbers(log) | {
        "outside_at_midnight": outside[0], "calls": claude.calls,
        "failures": dict(sorted(failures.items())),
        "minutes": score.by_minutes(log, meters)}
