"""How often is the right piece near the top? Twenty questions, each way to search.

python count_found.py            the whole book
python count_found.py --places   the place of the right piece for every question
"""
import argparse

from search import known
from search.find import Book

SEARCHES = ["meaning", "words", "both", "best"]
parser = argparse.ArgumentParser()
parser.add_argument("--book", default="whole")
parser.add_argument("--cut", nargs="*", default=["length", "heading", "context"])
parser.add_argument("--places", action="store_true")


def places(book, way):
    """The place of the right piece among the first 20, for every question."""
    return [known.place(book.find(asked["ask"], way), asked)
            for asked in known.KNOWN["search"]]


def recall(found, first):
    return sum(1 for place in found if place and place <= first)


def main():
    asked = parser.parse_args()
    print("Right piece in the first 5 / in the first 20, of 20 questions")
    print("cut by   " + "".join(f"{way:>12}" for way in SEARCHES))
    for cut in asked.cut:
        book = Book(f"{asked.book}-{cut}")
        rows = [places(book, way) for way in SEARCHES]
        print(f"{cut:9}" + "".join(
            f"{recall(row, 5):>7} / {recall(row, 20):<2}" for row in rows))
        if asked.places:
            for question, *found in zip(known.KNOWN["search"], *rows):
                print(f"{question['ask'][:44]:45}" + "".join(
                    f"{place or '-':>8}" for place in found))


if __name__ == "__main__":
    main()
