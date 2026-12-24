"""The tools of the desk, in the form that the Agent SDK wants."""
from claude_agent_sdk import SdkMcpTool, create_sdk_mcp_server

import tools
from search.tool import as_text
from tool_list import TOOL_LIST

LOOKING = ("look_up_booking", "read_manual", "find_home")  # these change nothing


def server(names=LOOKING, run=tools.run, more=None):
    """`run` does the work, `more` adds a sentence to what Claude reads about a tool."""
    return create_sdk_mcp_server("desk", tools=[
        _tool(one, run, (more or {}).get(one["name"], ""))
        for one in TOOL_LIST if one["name"] in names
    ])


def _tool(described, run, more):
    async def handler(values):
        result = await run(described["name"], values)
        return {"content": [{"type": "text", "text": as_text(result)}]}

    return SdkMcpTool(
        name=described["name"],
        description=described["description"] + more,
        input_schema=described["input_schema"],
        handler=handler,
    )
