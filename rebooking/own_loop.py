"""Harness 1: our own loop. python rebooking/own_loop.py"""
import asyncio

import desk_folder  # noqa: F401
from anthropic import AsyncAnthropic

import clock
import prices
import settings
from rebooking import night, small_task as task

TOOL = {"name": "look_up_booking", "description": task.ABOUT, "input_schema": task.FORM}


async def main():
    night.in_memory()
    claude, start, cents, tokens = AsyncAnthropic(), clock.now(), 0, 0
    talk = [{"role": "user", "content": task.ASK}]
    while True:
        reply = await claude.messages.create(
            model=settings.MODEL, max_tokens=1_000, system=task.SYSTEM, tools=[TOOL],
            thinking=settings.THINKING, messages=talk)
        usage = reply.usage.to_dict()
        cents += prices.cents(settings.MODEL, usage)
        tokens += prices.tokens_in(usage)
        talk.append({"role": "assistant", "content": reply.content})
        if reply.stop_reason != "tool_use":
            break
        talk.append({"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": block.id,
             "content": task.look_up_booking(**block.input)}
            for block in reply.content if block.type == "tool_use"]})
    text = "".join(block.text for block in reply.content if block.type == "text")
    task.show(text, "in this program", f"a list of {len(talk)} messages in our memory",
              tokens, clock.now() - start, cents, "any line of our own code")


if __name__ == "__main__":
    asyncio.run(main())
