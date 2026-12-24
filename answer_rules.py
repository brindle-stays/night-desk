"""Answer a question from the house rules, and show the sentence it rests on.

python answer_rules.py "Can I bring my dog to Fern Cottage on 3 April?"
"""
import argparse
import asyncio
import textwrap

from search.answer import SYSTEM, answer
from search.calls import bill_line
from search.check import check
from search.find import Book
from search.pages import in_words

KEEP = 5  # so many pieces go to Claude
SURE = " Then say in percent how sure you are."

parser = argparse.ArgumentParser()
parser.add_argument("question")
parser.add_argument("--index", default="whole-context")
parser.add_argument("--way", default="best")
parser.add_argument("--sure", action="store_true", help="ask how sure Claude is")


def show(text, before=""):
    print(textwrap.fill(text, 86, initial_indent=before,
                        subsequent_indent=" " * len(before)))


def show_source(text, piece):
    heading = piece["text"].splitlines()[piece["text"].startswith("[")][:30]
    show(f'"{text}"', "  > ")
    show(f"{piece['page']}, {heading}, valid from {in_words(piece['valid_from'])}",
         "    ")


async def main():
    asked = parser.parse_args()
    pieces = Book(asked.index).find(asked.question, asked.way, KEEP)
    system = SYSTEM + SURE if asked.sure else SYSTEM
    text, quotes = await answer(asked.question, pieces, system)
    show(text)
    for quote in quotes[:2]:
        show_source(*quote)
    faults = check(asked.question, text, quotes)
    print("Check: " + ("; ".join(faults) + ". Not sent." if faults else "good."))
    print(bill_line())


if __name__ == "__main__":
    asyncio.run(main())
