"""Make an index: python make_index.py ruth context

The book is "ruth" (three cottages) or "whole". The way to cut is "length", "heading"
or "context". With --day 2026-12-01 it is the index as somebody made it on that day.
"""
import argparse

import clock
import settings
from search import index

parser = argparse.ArgumentParser()
parser.add_argument("book", choices=["ruth", "whole"])
parser.add_argument("way", choices=["length", "heading", "context"])
parser.add_argument("--day", default=settings.TODAY)
parser.add_argument("--name", help="how the file is called, if not book-way")


def main():
    asked = parser.parse_args()
    start = clock.now()
    pieces, file = index.make(asked.book, asked.way, asked.day, asked.name)
    pages = len({piece["file"] for piece in pieces})
    print(f"{pages:,} pages, {len(pieces):,} pieces, cut by {asked.way}")
    print(f"{file.name}: {file.stat().st_size / 1e6:.2f} MB, "
          f"{clock.now() - start:.1f} seconds")


if __name__ == "__main__":
    main()
