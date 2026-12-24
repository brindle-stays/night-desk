"""Where was the answer lost? Two tests: python where.py 1

1 to 5 are five broken answers from broken.json. The question works too.
"""
import asyncio
import json
import re
import sys
import textwrap

import settings
from search import known
from search.answer import SYSTEM, answer
from search.calls import bill_line
from search.cut import cut
from search.find import Book
from search.pages import in_words, pages

WIDE, KEEP = 20, 5
FILE = settings.FOLDER / "broken.json"
# Nobody has written a new date into this prompt since the service was started.
PROMPTS = {"today": SYSTEM, "at the start of the service": SYSTEM.replace(
    f"Monday, {settings.TODAY}", "Friday, 2027-02-12")}


def pick(asked):
    cases = json.loads(FILE.read_text(encoding="utf-8"))
    for number, case in enumerate(cases, start=1):
        if asked in (str(number), case["ask"]):
            return case
    raise SystemExit("python where.py 1, up to 5")


def by_hand(case):
    """The right piece, taken from the page itself. No search has touched it."""
    page = next(page for page in pages() if page["title"] == case["page"])
    return [piece for piece in cut(page, "context") if known.right(piece, case)]


def follow(book, case):
    """The four places where the right piece can be lost before Claude reads it."""
    valid = by_hand(case)[0]["valid_from"]
    same = [piece for piece in book.pieces if piece["page"] == case["page"]]
    if not same or same[0]["valid_from"] != valid:
        old = in_words(same[0]["valid_from"]) if same else "nothing"
        return f"the page: the index holds the one of {old}, not of {in_words(valid)}"
    if not known.place(same, case):
        return "the cut: the sentence that answers is in two pieces"
    way = "both" if case["way"] == "best" else case["way"]
    place = known.place(book.find(case["ask"], way, len(book.pieces)), case)
    if place > WIDE:
        return f"the search: place {place:,}, and only {WIDE} are read"
    last = known.place(book.find(case["ask"], case["way"], WIDE), case)
    if last > KEEP:
        return f"the sorting: from place {place} to {last}, and only {KEEP} go out"
    return None


async def main():
    case = pick(sys.argv[1])
    book, system = Book(case["index"]), PROMPTS[case["prompt"]]
    found = book.find(case["ask"], case["way"], WIDE)[:KEEP]
    given, _ = await answer(case["ask"], found, system)
    helped, _ = await answer(case["ask"], by_hand(case), system)
    fine = bool(re.search(rf"\b{case['right']}\b", helped))
    lost = follow(book, case)

    print(f"Guest:  {case['ask']}")
    print("Answer: " + textwrap.shorten(given, 78))
    print(f"Test 1, with the right piece by hand: {'right' if fine else 'still wrong'}")
    print("        " + textwrap.shorten(helped, 78))
    print(f"Test 2, the right piece among those it got: {'no' if lost else 'yes'}")
    print("Lost at " + (lost or "the answer: the piece was there. Look at the prompt"))
    print(bill_line())


if __name__ == "__main__":
    asyncio.run(main())
