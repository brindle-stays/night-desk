"""One small task, done three times: by our loop, by the Agent SDK, by Anthropic."""
import json

import bookings

SYSTEM = "You are the Night Desk of Brindle Stays. Answer in two short sentences."
ASK = "Nora Blake here, BR-4471. Which home did I book, and for how many people?"
ABOUT = "The guest, the home, the party and the nights of one booking."
FORM = {
    "type": "object",
    "properties": {"booking": {"type": "string"}},
    "required": ["booking"], "additionalProperties": False,
}


def look_up_booking(booking):
    """The tool is ours in all three. Only the loop around it changes its owner."""
    card = bookings.card(booking)
    return json.dumps({name: card.get(name) for name in
                       ("guest", "home", "town", "party", "first_night", "last_night")})


def show(answer, loop, state, tokens, seconds, cents, no):
    print(f"{answer}\n")
    print(f"the loop runs   {loop}")
    print(f"the state is    {state}")
    print(f"who can say no  {no}")
    print(f"{tokens:,} tokens in, {seconds:.1f} seconds, {cents:.2f} cents")
