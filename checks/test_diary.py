"""The diary of a team: who did what, and how many pages each one read."""
from claude_agent_sdk import AssistantMessage, TaskNotificationMessage, ToolUseBlock

from rebooking.agent import Run
from rebooking.diary import Diary


def ask(name, values, call="c1", helper=None):
    block = ToolUseBlock(id=call, name=name, input=values)
    return AssistantMessage(content=[block], model="none", parent_tool_use_id=helper)


def back(call):
    return TaskNotificationMessage(
        subtype="task_notification", data={}, task_id="t1", status="completed",
        output_file="", summary="", uuid="u1", session_id="s1", tool_use_id=call)


def test_the_team_is_written_down():
    diary = Diary("lead")
    diary(ask("Agent", {"subagent_type": "by_needs"}, call="h1"))
    for home in ("Tern House", "Orchard Lodge", "Tern House"):
        diary(ask("mcp__desk__read_manual", {"home": home}, helper="h1"))
    diary(back("h1"))
    diary.end(Run(form={"homes": [{"home": "Orchard Lodge"}]}, cents=15.0))
    said = [line.split(" s  ")[-1] for line in diary.lines]
    assert said[:3] == ["lead         sends off by_needs",
                        "by_needs     is back, after 3 manuals",
                        "lead         answers Orchard Lodge, after 0 manuals"]
    assert said[-1].endswith("15.0 cents, 3 manuals read, of 2 homes")
