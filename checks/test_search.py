"""python -m unittest checks.test_search: no request to Claude, no model needed."""
import re
import unittest
from types import SimpleNamespace

import database
import settings
from search import known, web
from search.check import check
from search.cut import cut
from search.pages import every_page, pages
from search.words import WordList

ALL, VALID = every_page(), pages(day="2027-03-15")
BY_TITLE = {page["title"]: page for page in VALID}


class TheBook(unittest.TestCase):
    def test_every_home_and_owner_has_one_valid_page(self):
        self.assertEqual(len(VALID), 2_400 + 310)
        self.assertEqual(len(ALL), 2_711)

    def test_manuals_say_what_the_database_says(self):
        for home in database.rows("SELECT name, town, manual FROM homes"):
            text = " ".join(BY_TITLE[f"{home['name']}, {home['town']}"]["text"].split())
            for line in home["manual"].splitlines():
                fact = line.split(": ", 1)[-1]
                if line.startswith("HR-"):
                    number, fact = line.split(" ", 1)
                    self.assertIn(f"## {number} ", text)
                elif not line.startswith(("Getting", "Heating", "Power", "Car")):
                    continue
                self.assertIn(fact, text, home["name"])

    def test_rule_numbers_are_unique(self):
        numbers = [n for page in VALID
                   for n in re.findall(r"^## ((?:HR|OR)-\d+)", page["text"], re.M)]
        self.assertEqual(len(numbers), len(set(numbers)))

    def test_hr_214_exists_twice(self):
        both = sorted(p["valid_from"] for p in ALL if "## HR-214 " in p["text"])
        self.assertEqual(both, ["2026-04-01", "2027-01-01"])
        self.assertIn("until 31 March", BY_TITLE["Fern Cottage, Fernhollow"]["text"])


class TheSearch(unittest.TestCase):
    def test_every_question_has_exactly_one_right_piece(self):
        for asked in known.KNOWN["search"]:
            whole = [p for p in cut(BY_TITLE[asked["page"]], "context")
                     if known.right(p, asked)]
            self.assertEqual(len(whole), 1, asked["ask"])

    def test_a_rule_number_is_one_word(self):
        words = WordList(["HR-214 Dogs", "HR-2140 Dogs", "214 dogs"])
        self.assertEqual(words.best("What does HR-214 say?", 3), [0])

    def test_the_check(self):
        old = next(p for p in ALL if p["file"].endswith("2026.md"))
        quote = "Dogs are allowed all year, on the ground floor."
        ask, new = "My dog at Fern Cottage?", BY_TITLE["Fern Cottage, Fernhollow"]
        self.assertIn("replaced on 1 January 2027",
                      check(ask, "Yes.", [(quote, cut(old, "context")[0])])[0])
        good = [("Dogs are allowed until 31 March.", cut(new, "context")[0])]
        self.assertEqual(check(ask, "Yes, until 31 March.", good), [])
        self.assertIn("55", check(ask, "It costs $55.", good)[0])
        self.assertIn("Fern", check("My dog at Mill Cottage?", "Yes.", good)[0])
        self.assertEqual(check(ask, "Yes.", []), ["it names no source"])


class TheWeb(unittest.TestCase):
    def test_what_is_shown_comes_after_the_search(self):
        page = SimpleNamespace(url="https://www.nyc.gov/ferry")
        said = SimpleNamespace(cited_text="It is  free.", url=page.url)
        reply = SimpleNamespace(content=[
            SimpleNamespace(type="text", text="Let me look.", citations=None),
            SimpleNamespace(type="web_search_tool_result", content=[page, page]),
            SimpleNamespace(type="text", text="It is free.", citations=[said])])
        self.assertEqual(web.answer_of(reply), "It is free.")
        self.assertEqual(web.found_in(reply), [page.url])
        self.assertEqual(web.quotes_in(reply), [["It is free.", page.url]])


class TheCode(unittest.TestCase):
    def test_it_fits_on_the_screen(self):
        files = [*settings.FOLDER.glob("search/*.py"), *(settings.FOLDER / name for name in
                 ("ask_rules.py", "ask_web.py", "answer_rules.py", "where.py",
                  "make_index.py", "search_rules.py", "count_found.py", "make_rules.py"))]
        for file in files:
            lines = file.read_text(encoding="utf-8").splitlines()
            self.assertLessEqual(max(map(len, lines), default=0), 88, file.name)
            self.assertLessEqual(len(lines), 80, file.name)


if __name__ == "__main__":
    unittest.main()
