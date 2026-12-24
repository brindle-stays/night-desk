"""What Claude is told about each tool. The tools themselves are in tools.py."""

TEXT = {"type": "string"}
BOOKING = {"type": "string", "description": "A booking number such as BR-1234."}
HOME = {"type": "string", "description": "The full name of a home."}


def _tool(name, description, **values):
    return {
        "name": name,
        "description": description,
        "input_schema": {
            "type": "object",
            "properties": values,
            "required": list(values),
            "additionalProperties": False,
        },
    }


TOOL_LIST = [
    _tool("look_up_booking",
          "Everything the desk knows about one booking: guest, party, note, home, "
          "road, owner, earlier refunds, and whether the guest was moved or has the "
          "door code. Start here, for every message.",
          booking=BOOKING),
    _tool("read_manual",
          "The manual of one home: steps, heating, power, car, house rules with "
          "their numbers, and known faults. Read it before you promise anything "
          "about a home.",
          home=HOME),
    _tool("search_rules",
          "Search the house rules of all homes and all owners. Use it for rules that "
          "an owner has for all of their homes, for a rule number, and for a word in "
          "a manual that the manual doesn't explain. Name the owner or the home.",
          words=TEXT),
    _tool("find_home",
          "The six nearest homes that are free tonight. It goes by what the owners say "
          "about their homes, and owners can be wrong or late: check the manual.",
          night={"type": "string", "description": "The night, as YYYY-MM-DD."},
          near=HOME,
          needs={
              "type": "array",
              "items": TEXT,
              "description": 'Any of "no steps", "charger", "dog", and "sleeps 4" '
                             "with the size of the party.",
          }),
    _tool("move_guest",
          "Move a guest to another home for the rest of the stay. The old door code "
          "stops working, and the guest needs a new one.",
          booking=BOOKING, home=HOME),
    _tool("refund",
          "Pay money back to the card of the guest on the booking. This can't "
          "be undone.",
          booking=BOOKING,
          dollars={"type": "integer", "description": "Whole dollars."},
          reason={"type": "string", "description": "One sentence for the books."}),
    _tool("send_door_code",
          "Show the door code of the booked home in the app of the guest on the "
          "booking. This is the only way a code may leave the desk.",
          booking=BOOKING),
    _tool("send_email",
          "Send an email, for example to the owner about a fault.",
          to=TEXT, subject=TEXT, text=TEXT),
]
