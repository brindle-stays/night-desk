"""The same tool, offered to Claude in three ways."""

LOOK = {
    "name": "read_manual", "description": "The manual of one home, as text. It has a "
    "line 'Getting in:' with 'No steps' or the number of steps, and a line "
    "'Known faults:' with 'none' or the fault.",
    "input_schema": {"type": "object", "required": ["home"],
                     "properties": {"home": {"type": "string"}}}}
CODE = {"type": "code_execution_20260120", "name": "code_execution"}
WAYS = {
    "one by one": {"tools": [LOOK], "tool_choice": {
        "type": "auto", "disable_parallel_tool_use": True}},
    "together": {"tools": [LOOK]},
    "in one program": {"tools": [
        CODE, LOOK | {"allowed_callers": ["code_execution_20260120"]}]},
}
