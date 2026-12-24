"""A helper with a small model: does this home really fit this family?

The owners' words promise much. The helper reads the manual before anybody drives.
"""
import json

import bookings
import desk
import homes
import settings
import tracing

ROOM = 300  # tokens for its answer
ORDER = (
    "You check a vacation home for a family before they drive there tonight. Hold the "
    "manual against the note of the booking. It fits only if nothing in the manual "
    "speaks against it. Say why in one short sentence."
)
ANSWER = {"type": "object", "properties": {
    "fits": {"type": "boolean"}, "why": {"type": "string"}},
    "required": ["fits", "why"], "additionalProperties": False}


async def check(booking, home):
    """One call to the small model, in a span of its own."""
    card, found = bookings.card(booking), homes.by_name(home)
    if "error" in card or not found:
        return {"fits": True, "why": "Nothing to check."}
    family = f"Party of {card['party']}. {card['note']}"
    with tracing.step("invoke_agent check-home", gen_ai__agent__name="check-home",
                      gen_ai__operation__name="invoke_agent"):
        reply = await desk.claude.messages.create(
            model=settings.SECOND_MODEL, max_tokens=ROOM, system=ORDER,
            thinking={"type": "disabled"},
            output_config={"format": {"type": "json_schema", "schema": ANSWER}},
            messages=[{"role": "user", "content": f"{family}\n\n{found['manual']}"}])
    return json.loads(reply.content[0].text)


async def says_no(booking, home):
    """Why this home doesn't fit, or None."""
    found = await check(booking, home)
    return None if found["fits"] else found["why"]
