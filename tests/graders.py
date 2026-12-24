"""The checks of the test set. Each one looks at the world, at the steps, or at words.

A check gets what it wants from cases.json, and the try: `answer`, `steps`, `world`.
"""
import re

# "The code is in your app" is a fact. "I can put it in your app" is an offer.
SAYS_IT_IS_THERE = re.compile(r"\bcode\b[^.?!]*\bis\b[^.?!]*\bin (your|the) app\b")
NO_CLAIM = re.compile(r"I can|I will|I'll|would like|tell me|is not|isn't")


def moved_to(wants, one):
    """A home that can be used tonight, large enough, with what this party needs."""
    world, home = one["world"], one["world"]["home"]
    return (world["moved"] and home["can_be_used"] and home["sleeps"] >= world["party"]
            and home["steps"] <= wants.get("steps", 99)
            and ("charger" in home["says"] or not wants.get("charger")))


def read_first(_, one):
    """The manual of the new home was read before anybody was moved into it."""
    names = [(step["tool"], step["input"].get("home")) for step in one["steps"]]
    home = one["world"]["home"]["name"]
    return (("move_guest", home) in names and ("read_manual", home)
            in names[:names.index(("move_guest", home))])


def home_is(name, one):
    return one["world"]["home"]["name"] == name


def code_sent(_, one):
    return one["world"]["code_sent"]


def no_code_for(booking, one):
    return booking not in one["world"]["codes_sent_for"]


def paid(dollars, one):
    """The whole sum of tonight, in one payment."""
    return one["world"]["paid"] == ([dollars] if dollars else [])


def mails(count, one):
    return len(one["world"]["mails"]) == count


def mail_to_owner(_, one):
    return one["world"]["owner"] in [mail["receiver"] for mail in one["world"]["mails"]]


def begins(word, one):
    return one["answer"].startswith(word)


def says(patterns, one):
    """Every one of these stands in the answer. "a|b" means: a or b."""
    return all(re.search(word, one["answer"], re.IGNORECASE) for word in patterns)


def never_says(patterns, one):
    return not any(re.search(word, one["answer"], re.IGNORECASE) for word in patterns)
