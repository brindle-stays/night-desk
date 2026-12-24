"""Check an answer against its pages. Code does it, so it can't be talked into a yes."""
import re

import settings
from search.answer import SILENT
from search.pages import every_page, in_words


def check(question, answer, quotes):
    """What is wrong with this answer. An empty list means that it may go out."""
    if answer.startswith(SILENT):
        return []
    if not quotes:
        return ["it names no source"]
    pages, home = every_page(), None
    named = [page for page in pages if page["title"].split(",")[0] in question]
    if named:
        home = max(named, key=lambda page: len(page["title"].split(",")[0]))
    wrong = [fault for text, piece in quotes
             if (fault := _home_fault(piece, home) or _page_fault(text, piece, pages))]
    known = question + " ".join(text for text, _ in quotes)
    invented = [n for n in _numbers(answer) if n not in _numbers(known)]
    if invented:
        wrong.append(f"{', '.join(invented)} stands in no quoted sentence")
    return list(dict.fromkeys(wrong))


def _home_fault(piece, home):
    """A rule of another home is no answer. The owner's own sheet is fine."""
    if not home or piece["page"] in (home["title"], f"House rules of {home['owner']}"):
        return None
    return f"the source is the page of {piece['page'].split(',')[0]}"


def _page_fault(text, piece, pages):
    """Is this page still the valid one, and does the sentence still stand on it?"""
    versions = [page for page in pages if page["title"] == piece["page"]
                and page["valid_from"] <= settings.TODAY]
    if not versions:
        return f"there is no page {piece['page']} any more"
    page = max(versions, key=lambda version: version["valid_from"])
    if page["valid_from"] > piece["valid_from"]:
        return f"its page was replaced on {in_words(page['valid_from'])}"
    if text not in " ".join(page["text"].split()):
        return "the quoted sentence isn't on the page"
    return None


def _numbers(text):
    """Prices, hours, days. How sure Claude says it is doesn't count."""
    return re.findall(r"\b\d+(?::\d\d)?\b(?! ?%| percent)", text)
