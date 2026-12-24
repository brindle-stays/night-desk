"""Make rules/: a manual for each of the 2,400 homes and a sheet for each owner.

The facts come from data/brindle.db, so a page never says something else than the desk's
own data. The seed is fixed, and everybody gets the same book.
"""
import json
import random
import shutil

import database
import settings
from making.manual_pages import manual_page
from making.owner_sheets import owner_sheet, village_words

SEED = 214
MAKING = settings.FOLDER / "making"
RULES = settings.FOLDER / "rules"
RUTH = 2  # her pages are written by hand, in making/ruth/

HOMES = """
    SELECT h.id, h.name, h.town, h.says, h.manual, h.owner, o.name AS owner_name
    FROM homes h JOIN owners o ON o.id = h.owner ORDER BY h.id
"""


def read(name):
    return json.loads((MAKING / name).read_text(encoding="utf-8"))


def write(folder, name, text):
    (RULES / folder / name).write_text(text, encoding="utf-8")


def file_name(number, name, digits):
    return f"{number:0{digits}}-{name.lower().replace(' ', '-')}.md"


def main():
    topics, sheets, dice = read("topics.json"), read("sheets.json"), random.Random(SEED)
    for folder in ("homes", "owners"):
        (RULES / folder).mkdir(parents=True, exist_ok=True)

    words = {}
    for owner in database.rows("SELECT * FROM owners ORDER BY id"):
        words[owner["id"]] = village_words(sheets, dice)
        if owner["id"] != RUTH:
            text = owner_sheet(owner, sheets, topics["slots"], words[owner["id"]], dice)
            write("owners", file_name(owner["id"], owner["name"], 3), text)
    for home in database.rows(HOMES):
        if home["owner"] != RUTH:
            text = manual_page(home, topics, words[home["owner"]], dice)
            write("homes", file_name(home["id"], home["name"], 4), text)
    for page in (MAKING / "ruth").glob("*.md"):
        folder = "owners" if page.name == "002-ruth-keller.md" else "homes"
        shutil.copy(page, RULES / folder / page.name)

    pages = list(RULES.rglob("*.md"))
    size = sum(len(page.read_text(encoding="utf-8")) for page in pages)
    print(f"rules/: {len(pages):,} pages, {size:,} characters")


if __name__ == "__main__":
    main()
