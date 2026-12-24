"""Search the rule book: python search_rules.py "What does HR-214 say?" --way words

The way is "meaning", "words", "both", or "best" (both, then sorted by a second model).
"""
import argparse

import clock
from search import known
from search.find import Book

parser = argparse.ArgumentParser()
parser.add_argument("question")
parser.add_argument("--index", default="whole-context")
parser.add_argument("--way", default="both",
                    choices=["meaning", "words", "both", "best"])


def short(piece):
    """One line for one piece: its page and its first words."""
    heading = [line for line in piece["text"].splitlines() if line[:1] not in "[#"][0]
    return f"{piece['page']} | {heading}"[:80]


def main():
    asked = parser.parse_args()
    book = Book(asked.index)
    book.find(asked.question, asked.way)  # the first time loads the models
    start = clock.now()
    found = book.find(asked.question, asked.way)
    print(f"{asked.index}: {len(book.pieces):,} pieces, searched by {asked.way}, "
          f"{clock.now() - start:.2f} seconds")
    for number, piece in enumerate(found[:5], start=1):
        print(f"{number:3}  {short(piece)}")

    right = known.about(asked.question)
    if right:
        way = "both" if asked.way == "best" else asked.way
        place = known.place(found, right) or known.place(
            book.find(asked.question, way, len(book.pieces)), right)
        print(f"The right piece ({right['page']}): place {place or 'none, it was cut'}")


if __name__ == "__main__":
    main()
