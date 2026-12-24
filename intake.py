"""How a message is put in front of Claude: the night, the time, who, and the words."""
from datetime import date

import settings


def describe(message):
    """The first thing Claude reads. What the guest wrote stands apart."""
    night = date.fromisoformat(settings.TODAY)
    minutes = settings.DESK_OPENS * 60 + message["at"] // 60
    sender = "the guest's app" if message["sender"] == "guest" else "an owner's system"
    return (
        f"Tonight is {night:%A}, {settings.TODAY}. "
        f"It is {minutes // 60 % 24:02}:{minutes % 60:02}.\n"
        f"This message came from {sender}, for booking {message['booking']}:\n"
        f"<message>\n{message['text']}\n</message>"
    )
