"""Harness 2: the loop of the Agent SDK. python rebooking/sdk_loop.py"""
import asyncio
import os
from pathlib import Path

import desk_folder  # noqa: F401
from claude_agent_sdk import SdkMcpTool, create_sdk_mcp_server

from rebooking import agent, night, small_task as task


async def look_up_booking(values):
    return {"content": [{"type": "text", "text": task.look_up_booking(**values)}]}


def saved_talk(session):
    """The SDK writes every message into a file on this computer."""
    home = Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude"))
    return next(home.glob(f"projects/*/{session}.jsonl"))


async def main():
    night.in_memory()
    tool = SdkMcpTool("look_up_booking", task.ABOUT, task.FORM, look_up_booking)
    result = await agent.run(task.ASK, agent.options(
        task.SYSTEM, mcp_servers={"desk": create_sdk_mcp_server("desk", tools=[tool])}))
    file = saved_talk(result.session)
    task.show(result.text, "in a program beside ours, started by the SDK",
              f"a file on our disk, {file.name[:13]}...jsonl",
              result.tokens_in, result.seconds, result.cents,
              "rules, a script before the tool, our callback")


if __name__ == "__main__":
    asyncio.run(main())
