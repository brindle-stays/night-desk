"""Read the pages of the rule book: Markdown files with a small head."""
from datetime import date, datetime

import settings

RULES = settings.FOLDER / "rules"
SMALL = {"ruth": "Ruth Keller"}  # a small book is one owner's


def pages(book="whole", day=settings.TODAY):
    """The pages that are valid on this day: of two versions, only the newer one."""
    owner = SMALL.get(book, book)
    newest = {}
    for page in every_page():
        if owner not in ("whole", page["owner"]) or page["valid_from"] > day:
            continue
        known = newest.get(page["title"])
        if not known or page["valid_from"] > known["valid_from"]:
            newest[page["title"]] = page
    return list(newest.values())


def every_page():
    """All that lies in the folder, the pages of last season too."""
    return [read(file) for file in sorted(RULES.rglob("*.md"))]


def read(file):
    """One page: its head as fields, its text as it stands."""
    text = file.read_text(encoding="utf-8")
    title, owner, valid_from = [line for line in text.splitlines() if line][:3]
    since = datetime.strptime(valid_from.removeprefix("Valid from: "), "%d %B %Y")
    return {
        "file": file.relative_to(RULES).as_posix(),
        "title": title.removeprefix("# "),
        "owner": owner.removeprefix("Owner: "),
        "valid_from": since.date().isoformat(),
        "text": text,
    }


def in_words(day):
    """2027-01-01 as it stands on the page: 1 January 2027."""
    day = date.fromisoformat(day)
    return f"{day.day} {day:%B %Y}"
