"""The parts around the agent: the record, the steps, the homes, the memory."""
import asyncio
import json
import tempfile
from pathlib import Path

import database
import desk
import fast_time
import settings
from fake_claude import MESSAGE, good, play
from rebooking import connectors, events, fits, long_case, memory_pages, night
from rebooking.steps import Steps

BOOKING = "BR-4471"
LOOK = [{"type": "tool_use", "id": "toolu_1", "name": "look_up_booking",
         "input": {"booking": BOOKING}}]
PAY = {"booking": BOOKING, "dollars": 180, "reason": "lost night"}


def refunds():
    return len(database.rows("SELECT 1 FROM payments WHERE booking = ?", BOOKING))


def pay_twice(trust, written):
    """Pay, lose the line in the record (or not), and pay again in a new process."""
    with tempfile.TemporaryDirectory() as folder:
        settings.TODAY = night.NIGHT
        events.FILE = Path(folder) / "events.jsonl"
        database.use(database.copy())
        asyncio.run(Steps(trust).run("refund", PAY))
        if not written:
            events.FILE.unlink()
        asyncio.run(Steps(trust).run("refund", PAY))
        return refunds()


def test_our_record_helps_only_when_it_was_written():
    assert pay_twice("conversation", written=True) == 2
    assert pay_twice("record", written=True) == 1
    assert pay_twice("record", written=False) == 2


def test_the_same_key_is_paid_once():
    assert pay_twice("world", written=False) == 1


def test_the_homes_that_look_right():
    night.in_memory()
    assert fits.problems(BOOKING, "Orchard Lodge") == []
    assert fits.problems(BOOKING, "Harbor Loft") == ["14 steps"]
    assert fits.problems(BOOKING, "Quarry Barn") == ["3 steps"]
    assert fits.problems(BOOKING, "Tern House") == ["a known fault"]


def test_the_wrong_note_is_found():
    night.in_memory()
    old = memory_pages.read(memory_pages.TAKEN_OUT / "night-desk--tern-house.md")
    assert len(memory_pages.doubts(old)) == 3
    assert not any(memory_pages.doubts(page) for page in memory_pages.all_pages())


def test_192_tools_with_names_of_their_own():
    names = {tool["name"] for tool in connectors.all_tools()}
    assert len(names) == 192 and max(map(len, names)) <= 64


def test_the_long_talk_holds_every_fact():
    night.in_memory()
    text = json.dumps(long_case.talk(8)).lower()
    assert all(fact in text for fact in long_case.FACTS.values())


def test_a_loop_without_an_end_still_answers_the_guest():
    play(*[good(LOOK, "tool_use")] * settings.MAX_ROUNDS)
    case = fast_time.run(desk.handle(MESSAGE))
    assert case["small"] == "too many rounds" and BOOKING in case["answer"]
