"""Three ways to ask the rule book the same question.

python ask_rules.py prompt "..."   the whole small book stands in the prompt
python ask_rules.py once "..."     one search, then the answer
python ask_rules.py agent "..."    Claude searches by itself, as often as it wants
"""
import argparse
import asyncio
import textwrap

from search.answer import SYSTEM, answer, block, words_of
from search.calls import bill_line, send
from search.find import Book
from search.pages import pages

KEEP, MOST_SEARCHES = 5, 6
THINK = {"type": "adaptive"}  # so that its notes don't end up in the answer
SEARCH = {
    "name": "search_rules",
    "description": "Search the house rules of all 2,400 homes and 310 owners. Returns "
                   "the five best pieces. If a piece uses a word that you don't know "
                   "or names another rule, search for that next.",
    "input_schema": {"type": "object", "properties": {"words": {"type": "string"}},
                     "required": ["words"], "additionalProperties": False},
}
AGENT = SYSTEM + """
Your last message goes to the guest as it stands. Where yes or no answers the question,
its first word is Yes or No. Your own notes don't belong in it."""
parser = argparse.ArgumentParser()
parser.add_argument("way", choices=["prompt", "once", "agent"])
parser.add_argument("question")
parser.add_argument("--index", default="whole-context")
parser.add_argument("--owner", default="Ruth Keller", help="whose small book it is")


async def prompt(question, asked):
    """No search at all. From the second question on, the book is in the cache."""
    book = "\n".join(page["text"] for page in pages(asked.owner))
    system = [{"type": "text", "text": f"{SYSTEM}\n\n{book}",
               "cache_control": {"type": "ephemeral"}}]
    return words_of(await send(system, [{"role": "user", "content": question}]))


async def once(question, asked):
    """The question itself is the search. What it doesn't find is lost."""
    text, _ = await answer(question, Book(asked.index).find(question, "best", KEEP))
    return text


async def agent(question, asked):
    """Claude chooses the words, reads, and may look again with a better word."""
    book, talk = Book(asked.index), [{"role": "user", "content": question}]
    for turn in range(MOST_SEARCHES + 1):
        more = {} if turn < MOST_SEARCHES else {"tool_choice": {"type": "none"}}
        reply = await send(AGENT, talk, tools=[SEARCH], thinking=THINK, **more)
        talk.append({"role": "assistant", "content": reply.content})
        searches = [part for part in reply.content if part.type == "tool_use"]
        if not searches:
            return words_of(reply)
        if words_of(reply):  # a note to itself, before the next search
            print("  Claude: " + textwrap.shorten(words_of(reply), 78))
        talk.append({"role": "user", "content": [look(book, one) for one in searches]})


def look(book, asked):
    words = asked.input["words"]
    print(f"    search: {words}")
    found = [block(piece, cite=False) for piece in book.find(words, "best", KEEP)]
    return {"type": "tool_result", "tool_use_id": asked.id, "content": found}


async def main():
    asked = parser.parse_args()
    way = {"prompt": prompt, "once": once, "agent": agent}[asked.way]
    print(textwrap.fill(await way(asked.question, asked), 86))
    print(bill_line())


if __name__ == "__main__":
    asyncio.run(main())
