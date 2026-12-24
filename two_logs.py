"""One step of the desk, written down in two ways: as a sentence and as fields."""
import contextvars
import json

import clock

message_now = contextvars.ContextVar("message")
SENTENCES = {
    "look_up_booking": "Opened booking {booking}",
    "read_manual": "Read the manual of {home}",
    "search_rules": "Searched the rules for {words}",
    "find_home": "Looked for a free home near {near}",
    "move_guest": "Moved {booking} to {home}",
    "refund": "Paid back ${dollars} for {booking}",
    "send_door_code": "Door code sent for {booking}",
    "send_email": "Mail to {to}: {subject}",
}


def sentence(name, values, result):
    """How people write a log: every line reads well."""
    if "error" in result:
        return f"Sorry, that did not work: {result['error']}"
    return SENTENCES[name].format(**values)


def event(name, result):
    """The same step as named fields. Every line has the same ones."""
    message = message_now.get()
    return {"step": name, "ok": "error" not in result, "case": message["id"],
            "booking": message["booking"], "owner": message["owner"],
            "at": round(clock.now(), 1)}


def write_both(run, text_file, field_file):
    async def logged(name, values):
        result = await run(name, values)
        found = {}
        if isinstance(result, str) and result.startswith("{"):
            found = json.loads(result)
        text_file.write(sentence(name, values, found) + "\n")
        field_file.write(json.dumps(event(name, found)) + "\n")
        return result
    return logged
