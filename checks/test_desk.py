"""The loop, with replies that are written down here instead of coming from Claude."""
import json

import casebook
import desk
import fast_time
import prices
from fake_claude import MESSAGE, good, play

ASKS = [{"type": "tool_use", "id": "toolu_1", "name": "look_up_booking",
         "input": {"booking": "BR-4471"}}]
USAGE = {"input_tokens": 7_000, "output_tokens": 100,
         "cache_creation_input_tokens": 0, "cache_read_input_tokens": 0}


def test_it_asks_again_until_claude_is_done():
    asked = play(good(ASKS, "tool_use"), good())
    case = fast_time.run(desk.answer(MESSAGE))
    assert case["answer"] == "Hello Nora."
    assert [call["stop_reason"] for call in case["calls"]] == ["tool_use", "end_turn"]
    second = json.loads(asked[1].content)["messages"]
    assert second[2]["content"][0]["tool_use_id"] == "toolu_1"


def test_the_beginning_is_marked_for_the_cache():
    asked = play(good())
    fast_time.run(desk.answer(MESSAGE))
    request = json.loads(asked[0].content)
    assert request["system"][0]["cache_control"] == {"type": "ephemeral"}


def test_the_price_of_a_reply():
    assert round(prices.cents("claude-sonnet-5-5", USAGE), 2) == 1.50
    assert round(casebook.cents({"calls": [{"cents": 1.5}, {"cents": 0.5}]})) == 2
