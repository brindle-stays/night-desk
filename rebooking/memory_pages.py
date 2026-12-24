"""What the desk still knows next week: a folder of short pages.

Every page has one writer, a date and a source. Who else reads it can judge it, and only
its writer may change it.
"""
import shutil
from datetime import date

import database
import settings

FOLDER = settings.FOLDER / "rebooking" / "memory"
PAGES, TAKEN_OUT = FOLDER / "pages", FOLDER / "taken_out"
OLD = 14  # days, then somebody has to look again


def read(file):
    """The four lines at the top, and the text below them."""
    head, _, text = file.read_text(encoding="utf-8").partition("\n\n")
    lines = dict(line.split(": ", 1) for line in head.splitlines())
    return lines | {"file": file, "text": text.strip()}


def all_pages():
    return [read(file) for file in sorted(PAGES.glob("*.md"))]


def for_claude():
    """All pages together. They are few and short, so nothing has to be searched."""
    return "What earlier nights wrote down:\n\n" + "\n\n".join(
        f"[{page['about']}, {page['date']}, {page['writer']}, source: "
        f"{page['source']}]\n{page['text']}" for page in all_pages())


def write(writer, about, source, text):
    """The name of the file holds the writer: nobody can write over another's page."""
    name = f"{writer}--{about}".lower().replace(" ", "-")
    head = f"writer: {writer}\nabout: {about}\ndate: {settings.TODAY}\nsource: {source}"
    (PAGES / f"{name}.md").write_text(f"{head}\n\n{text}\n", encoding="utf-8")


def doubts(page):
    """Reasons to look at a page again. Code finds them, a person decides."""
    age = date.fromisoformat(settings.TODAY) - date.fromisoformat(page["date"])
    found = [f"{age.days} days old"] if age.days > OLD else []
    home = database.rows("SELECT manual FROM homes WHERE name = ?", page["about"])
    if home:
        found.append("about a home: the manual can be read again")
        fault = home[0]["manual"].split("Known faults: ")[1]
        if not fault.startswith("none"):
            found.append(f"the manual says today: {fault.split('. ')[0]}")
    return found


def take_out(name):
    """Out of every later run, and still here for the question who wrote it."""
    TAKEN_OUT.mkdir(exist_ok=True)
    shutil.move(PAGES / f"{name}.md", TAKEN_OUT / f"{name}.md")


def put_back(name):
    shutil.move(TAKEN_OUT / f"{name}.md", PAGES / f"{name}.md")


# What the desk goes by tonight. It is read once, when the desk starts.
HANDBOOK = (settings.FOLDER / "handbook.md").read_text(encoding="utf-8")
HANDBOOK += f"\n\n{for_claude()}"
