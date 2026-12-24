"""Cut a page into pieces. Three ways, chosen by one word."""
from search.pages import in_words

LENGTH = 500  # characters: about 120 tokens


def cut(page, way):
    """The pieces of one page, each with the page it came from."""
    return [
        {"page": page["title"], "file": page["file"], "owner": page["owner"],
         "valid_from": page["valid_from"], "text": text}
        for text in WAYS[way](page)
    ]


def by_length(page):
    """Every 500 characters, wherever that falls."""
    text = page["text"]
    return [text[start:start + LENGTH] for start in range(0, len(text), LENGTH)]


def by_heading(page):
    """One heading and what stands under it. The head of the page is left behind."""
    return [part.strip() for part in page["text"].split("\n## ")[1:]]


def with_context(page):
    """By heading, and one line in front: whose rule, which home, valid from when."""
    line = context_line(page)
    return [f"{line}\n{piece}" for piece in by_heading(page)]


def context_line(page):
    """Made by code from the head of the page. It costs nothing."""
    since = in_words(page["valid_from"])
    if page["title"].startswith("House rules of"):
        return f"[{page['title']}, for all of their homes, valid from {since}]"
    return f"[{page['title']}, a home of {page['owner']}, valid from {since}]"


WAYS = {"length": by_length, "heading": by_heading, "context": with_context}
