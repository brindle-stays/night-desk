"""Let Claude answer from found pieces, with a pointer to each sentence it used."""
import re
from datetime import date

import settings
from search import calls

SILENT = "The rules don't say."
SYSTEM = f"""You answer guests of Brindle Stays, which rents out vacation homes.
Answer only from the house rules in the search results, in one to three short sentences.
Begin with the answer, and write only what the guest should read.
Compare the dates in a rule with the dates of the guest.
If the rules don't answer the question, write only this: {SILENT}
Today is {date.fromisoformat(settings.TODAY):%A}, {settings.TODAY}."""


def block(piece, cite=True):
    """One piece as a search result. Each sentence can be pointed at on its own."""
    head, *lines = piece["text"].splitlines()
    sentences = [part for line in lines for part in re.split(r"(?<=[.:]) ", line)]
    return {
        "type": "search_result",
        "title": head,
        "source": piece["file"] if head.startswith("[") else "rule book",
        "content": [{"type": "text", "text": part + " "}
                    for part in sentences or [head] if part.strip()],
        "citations": {"enabled": cite},
    }


async def answer(question, pieces, system=SYSTEM):
    """The answer in words, and the sentences it rests on."""
    content = [block(piece) for piece in pieces]
    content.append({"type": "text", "text": question})
    reply = await calls.send(system, [{"role": "user", "content": content}])
    return words_of(reply), quotes_of(reply, pieces)


def words_of(reply):
    text = "".join(part.text for part in reply.content if part.type == "text")
    return " ".join(text.split())


def quotes_of(reply, pieces):
    """Each quoted sentence once, with the piece it was taken from."""
    quotes = {}
    for part in reply.content:
        for pointer in getattr(part, "citations", None) or []:
            text = " ".join(pointer.cited_text.split())
            quotes[text] = pieces[pointer.search_result_index]
    return list(quotes.items())
