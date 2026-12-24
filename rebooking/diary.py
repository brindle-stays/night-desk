"""One line for each step of a run, with the second in which it happened."""
from claude_agent_sdk import (
    AssistantMessage, TaskNotificationMessage, ToolResultBlock, ToolUseBlock,
    UserMessage,
)

import clock

SAYS = {"look_up_booking": "looks up the booking", "find_home": "searches for homes"}


class Diary:
    """Give it to agent.run as `seen`: it hears every message of the run."""

    def __init__(self, first):
        self.first, self.start, self.lines = first, None, []
        self.names = {None: first}   # a helper's messages carry the ID of its call
        self.read, self.reports = [], {}

    def __call__(self, message):
        self.start = self.start or clock.now()   # the agent is awake: the clock runs
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, ToolUseBlock):
                    self.step(message.parent_tool_use_id, block)
        elif isinstance(message, TaskNotificationMessage):
            who = self.names[message.tool_use_id]
            self.write(who, f"is back, after {self.manuals(who)}")
        elif isinstance(message, UserMessage) and isinstance(message.content, list):
            for block in message.content:
                who = self.names.get(getattr(block, "tool_use_id", None))
                if who and isinstance(block, ToolResultBlock):
                    self.reports[who] = block.content

    def step(self, helper, block):
        tool, who = block.name.split("__")[-1], self.names[helper]
        if tool == "Agent":
            self.names[block.id] = block.input["subagent_type"]
            self.write(who, f"sends off {self.names[block.id]}")
        elif tool == "read_manual":
            self.read.append((who, block.input["home"]))
        elif not helper and tool in SAYS:
            self.write(who, SAYS[tool])

    def manuals(self, who):
        count = sum(name == who for name, _ in self.read)
        return f"{count} manual" + "s" * (count != 1)

    def write(self, who, what):
        self.lines.append(f"{clock.now() - self.start:5.1f} s  {who:<12} {what}")
        print(self.lines[-1], flush=True)

    def end(self, result):
        """The answer, and what the whole run took."""
        home = result.form["homes"][0]["home"]
        self.write(self.first, f"answers {home}, after {self.manuals(self.first)}")
        homes = {home for _, home in self.read}
        seconds = clock.now() - self.start
        self.lines += ["", f"{seconds:.0f} seconds, {result.cents:.1f} cents, "
                       f"{len(self.read)} manuals read, of {len(homes)} homes"]
        print("\n".join(self.lines[-2:]))
