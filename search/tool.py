"""The rule book as two tools of the desk. Every piece can be pointed at."""
import asyncio
from functools import lru_cache

import settings
from search.answer import block
from search.find import Book

KEEP = 5
_book = None


def open_book():
    """Half a second, once: the service calls this before the first guest."""
    global _book
    if not _book:
        _book = Book(settings.RULES_INDEX)
        _book.homes = {}
        for piece in _book.pieces:
            name = piece["page"].split(",")[0]
            _book.homes.setdefault(name, []).append(with_number(piece))
    return _book


async def search_rules(words):
    """For rules of an owner, for many homes, or for a word nobody has explained."""
    open_book()
    return await asyncio.to_thread(_best, words)


@lru_cache(1_000)
def _best(words):
    """The same words find the same pieces, so they are searched only once."""
    return [with_number(piece) for piece in _book.find(words, "best", KEEP)]


async def read_manual(home):
    """The home is known, so nothing is searched: its page is opened."""
    found = open_book().homes.get(home)
    return found or {"error": f"There is no home called {home}."}


def with_number(piece):
    """Whose rule, and which one: this title comes back when Claude points here."""
    whose, heading = piece["text"].splitlines()[:2]
    return block(piece) | {"title": f"{whose} {heading}"}


def as_text(result):
    """For everybody who can't point at pieces: the same words, one after the other."""
    if isinstance(result, str):
        return result
    return "\n".join("".join(part["text"] for part in piece["content"])
                     for piece in result)
