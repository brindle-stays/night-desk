"""For each kind of failure the step that helps, and an honest end."""
import json

import desk
import fast_time
import settings
from fake_claude import HELLO, MESSAGE, bad, good, play

THINKING_ALOUD = [
    {"type": "text", "text": "Orchard Lodge fits."},
    {"type": "tool_use", "id": "toolu_1", "name": "look_up_booking",
     "input": {"booking": "BR-4471"}},
]


def handle(*replies):
    """One message through the whole desk: the case, and the requests it took."""
    asked = play(*replies)
    settings.GIVE_UP_AFTER, before = 0, settings.GIVE_UP_AFTER
    case = fast_time.run(desk.handle(MESSAGE))
    settings.GIVE_UP_AFTER = before
    return case, [json.loads(request.content) for request in asked]


def test_a_cut_answer_gets_more_room():
    case, asked = handle(good(HELLO, "max_tokens"), good())
    assert [one["max_tokens"] for one in asked] == [1_000, 4_000]
    assert case["answer"] == "Hello Nora." and not case["small"]


def test_a_refusal_goes_to_the_other_model():
    case, asked = handle(good([], "refusal"), good())
    assert asked[1]["model"] == settings.SECOND_MODEL and not case["small"]


def test_an_overload_goes_to_the_other_model():
    case, asked = handle(*[bad("overload")] * 4, good())
    assert asked[-1]["model"] == settings.SECOND_MODEL and not case["small"]


def test_without_money_only_the_small_answer_is_left():
    case, asked = handle(bad("money"))
    assert len(asked) == 1 and case["small"] == "money"
    assert "BR-4471" in case["answer"] and "call 911" in case["answer"]


def test_out_of_rounds_the_guest_never_reads_a_working_note():
    before, settings.MAX_ROUNDS = settings.MAX_ROUNDS, 2
    case, asked = handle(*[good(THINKING_ALOUD, "tool_use")] * 2)
    settings.MAX_ROUNDS = before
    assert len(asked) == 2 and case["small"] == "too many rounds"
    assert "fits" not in case["answer"] and "BR-4471" in case["answer"]
