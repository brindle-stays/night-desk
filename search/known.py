"""The questions whose right page we know: that is what a search is measured with."""
import json

import settings

FILE = settings.FOLDER / "questions.json"
KNOWN = json.loads(FILE.read_text(encoding="utf-8"))


def right(piece, asked):
    """The right piece: from the right page, with the sentence that answers whole."""
    return piece["page"] == asked["page"] and asked["says"] in piece["text"]


def place(pieces, asked):
    """Where the right piece stands in a list, or None."""
    for number, piece in enumerate(pieces, start=1):
        if right(piece, asked):
            return number
    return None


def about(question):
    """What we know about this question, or None."""
    for asked in KNOWN["search"] + KNOWN["ruth"]:
        if asked["ask"] == question and asked["page"]:
            return asked
    return None
