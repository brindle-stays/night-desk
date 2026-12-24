"""192 tools: 32 connectors to the booking systems of owners, with six tools each."""
import database

OWNERS = """
    SELECT o.name FROM owners o JOIN homes h ON h.owner = o.id
    GROUP BY o.id ORDER BY o.name = 'Ruth Keller' DESC, count(*) DESC, o.name LIMIT 32
"""
HOME = {"home": "Name of the home"}
NIGHT = {"night": "Night as YYYY-MM-DD"}
KINDS = {
    "list_free_nights": ("List the nights on which a home is free.",
                         HOME | {"month": "Month as YYYY-MM"}),
    "get_booking": ("Read one booking with guest, nights and price.",
                    {"booking": "Booking number, such as BR-4471"}),
    "hold_home": ("Hold a home for a guest for 30 minutes without booking it.",
                  HOME | NIGHT),
    "change_price": ("Change the price of one night.",
                     HOME | NIGHT | {"dollars": "New price in dollars"}),
    "report_damage": ("Report something broken in a home to the owner's caretaker.",
                      HOME | {"text": "What is broken and since when"}),
    "cleaning_status": ("Say whether a home is cleaned and ready for the next guest.",
                        HOME),
}


def all_tools():
    owners = [row["name"] for row in database.rows(OWNERS)]
    return [_tool(owner, kind) for owner in owners for kind in KINDS]


def _tool(owner, kind):
    about, values = KINDS[kind]
    fields = {name: {"type": "string", "description": text}
              for name, text in values.items()}
    return {
        "name": f"{owner.lower().replace(' ', '_')}__{kind}",
        "description": f"{about} Works only for homes of the owner {owner}, through "
                       f"the connector to the booking system of {owner}. Answers with "
                       "JSON.",
        "input_schema": {"type": "object", "properties": fields,
                         "required": list(fields)},
    }
