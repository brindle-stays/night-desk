"""The rule book in the desk: which pieces it gives, and which number it writes."""
import unittest
from types import SimpleNamespace

import fast_time
import replies
import tools
from checks import test_search


def said(text, *titles):
    return SimpleNamespace(type="text", text=text, citations=[
        SimpleNamespace(title=title) for title in titles])


def answer(*blocks):
    return replies.text_of(SimpleNamespace(content=blocks))


def test_code_writes_the_number_of_the_rule():
    leaving = "[Mill Cottage, Millwater] HR-217 Leaving"
    assert answer(said("<answer>Hello. "), said("Leave by 11:00.", leaving),
                  said("</answer>")) == "Hello. Leave by 11:00 (HR-217)."


def test_a_number_stands_there_once_and_only_for_a_rule():
    rule, heating = "[A] HR-9 Dogs", "[A] Heating"
    assert answer(said("<answer>No dogs, ", rule), said("never. ", rule),
                  said("It is warm.</answer>", heating)) == \
        "No dogs, (HR-9) never. It is warm."
    assert answer(said("<answer>No dogs", rule), said(" (HR-9).</answer>")) == \
        "No dogs (HR-9)."


def test_a_number_in_claudes_own_notes_does_not_count():
    rule = "[A] HR-9 Dogs"
    assert answer(said("HR-9 says no.", rule), said("<answer>"), said("No dogs.", rule),
                  said("</answer>")) == "No dogs (HR-9)."


def test_the_manual_comes_in_pieces_with_a_title():
    pieces = fast_time.run(tools.run("read_manual", {"home": "Mill Cottage"}))
    titles = [piece["title"] for piece in pieces]
    assert any("HR-217 Leaving" in title for title in titles)
    assert all(piece["citations"]["enabled"] for piece in pieces)


def test_the_checks_of_the_search():
    found = unittest.defaultTestLoader.loadTestsFromModule(test_search)
    result = unittest.TextTestRunner(verbosity=0).run(found)
    assert result.wasSuccessful() and result.testsRun > 8
