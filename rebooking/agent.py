"""Start an agent with the Agent SDK, watch it, and count what it used."""
import json
from dataclasses import dataclass, field

from claude_agent_sdk import (
    AssistantMessage, ClaudeAgentOptions, ResultMessage, ToolUseBlock, query,
)

import clock
import settings

FOLDER = settings.FOLDER / "rebooking"


@dataclass
class Run:
    """What one run did and what it cost."""
    text: str = ""
    form: dict | None = None     # the answer in a fixed form, if we asked for one
    calls: list = field(default_factory=list)    # name and values of every tool call
    helpers: list = field(default_factory=list)  # what each helper was told
    tokens_in: int = 0
    tokens_out: int = 0
    cents: float = 0.0
    seconds: float = 0.0
    session: str = ""
    waiting: object = None       # a call that waits for a person


def options(system, **more):
    """No tools of its own, no settings of this computer: only what we give it."""
    return ClaudeAgentOptions(**{
        "model": settings.MODEL, "system_prompt": system, "tools": [],
        "setting_sources": [], "allowed_tools": ["mcp__desk"], "max_turns": 40,
        "env": {"CLAUDE_AGENT_SDK_DISABLE_BUILTIN_AGENTS": "1"},
    } | more)


def brief(name):
    return (FOLDER / "briefs" / name).read_text(encoding="utf-8")


def form(name):
    """The fixed form of an answer: a schema that the SDK holds the agent to."""
    return {"type": "json_schema", "schema": json.loads(brief(name))}


async def run(prompt, chosen, seen=lambda message: None):
    """Follow one agent to its end."""
    result, start = Run(), clock.now()
    async for message in query(prompt=prompt, options=chosen):
        seen(message)
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, ToolUseBlock):
                    _note(result, block)
        if isinstance(message, ResultMessage):
            _finish(result, message)
    result.seconds = clock.now() - start
    return result


def _note(result, block):
    if block.name == "Agent":
        result.helpers.append(block.input)
    elif block.name.startswith("mcp__"):
        result.calls.append((block.name.split("__")[-1], block.input))


def _finish(result, message):
    result.text, result.form = message.result or "", message.structured_output
    result.session, result.waiting = message.session_id, message.deferred_tool_use
    result.cents = (message.total_cost_usd or 0) * 100
    for used in (message.model_usage or {}).values():
        result.tokens_in += (used["inputTokens"] + used["cacheReadInputTokens"]
                             + used["cacheCreationInputTokens"])
        result.tokens_out += used["outputTokens"]
