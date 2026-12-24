"""Lessons 05-01 to 05-03: spans, their cost and what we keep of a case."""
import json

import fake_claude
from traced_case import FIND, MOVE, asks, case, quiet

import find_leaks
import prices
import record
import span_file
import spend_of_case
import tracing


def fits(cut=False):
    text = '{"fits": true, "why": "No steps."}'
    said = [{"type": "text", "text": text[:12] if cut else text}]
    return fake_claude.good(said, "max_tokens" if cut else "end_turn")


def test_one_number_for_all_steps_of_a_case():
    done, spans = case(asks(FIND), asks(MOVE), fits(), fake_claude.good())
    names = [span["name"] for span in spans]
    assert names[0] == "invoke_agent night-desk" and spans[0]["parent"] is None
    assert {"execute_tool find_home", "POST /find",
            "invoke_agent check-home"} <= set(names)
    assert names.count("anthropic.messages.create") == 4
    known = {span["span"] for span in spans}
    assert all(span["parent"] in known for span in spans[1:])
    assert all(span["ok"] for span in spans)


def test_a_lost_number_makes_a_second_trace():
    _, spans = case(asks(FIND), fake_claude.good(), lose_number=True)
    assert "POST /find" not in [span["name"] for span in spans]
    alone = [span for span in span_file.read(tracing.FOLDER)
             if span["name"] == "POST /find"]
    assert alone[-1]["parent"] is None and alone[-1]["trace"] != spans[0]["trace"]


def test_a_cut_answer_of_the_helper_leaves_the_case_unfinished():
    _, spans = case(asks(MOVE), fits(cut=True), fake_claude.good())
    red = [span["name"] for span in spans if not span["ok"]]
    assert red == ["invoke_agent night-desk", "execute_tool move_guest"]
    assert spans[0]["fields"]["desk.result"] == "unfinished"


def test_only_model_calls_cost_money():
    done, spans = case(asks(FIND), fake_claude.good())
    calls = spend_of_case.model_calls(spans)
    assert len(calls) == 2
    everything = sum(span["fields"].get(spend_of_case.IN, 0) for span in spans)
    once = sum(span["fields"][spend_of_case.IN] for span in calls)
    assert everything == 2 * once
    bill = sum(prices.cents(call["fields"]["gen_ai.response.model"],
                            spend_of_case.usage(call)) for call in calls)
    assert abs(spend_of_case.cents(spans) - bill) < 1e-9


def test_the_numbers_hold_no_words():
    done, _ = case(asks(FIND), fake_claude.good())
    with quiet():
        record.keep_numbers(done["trace"])
    text = record.NUMBERS.read_text(encoding="utf-8")
    assert "BR-4471" in text and "Help." not in text and "Hello" not in text
    assert find_leaks.look(text, find_leaks.secrets()) == {"door codes": 0, "names": 0}


def test_words_end_on_their_date():
    done, _ = case(fake_claude.good())
    with quiet():
        record.keep_words(done, "complaint", 14)
    file, = record.WORDS.glob("*.json")
    until = json.loads(file.read_text(encoding="utf-8"))["until"]
    with quiet():
        record.clean(until)
    assert file.exists()
    with quiet():
        record.clean("2099-01-01")
    assert not file.exists()
