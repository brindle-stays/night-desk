"""Checks for the batch: every answer at its own message, and no false success."""
import json

import read_batch
import sort_batch


def _result(name, kind="succeeded", stop="end_turn", label="wifi"):
    text = json.dumps({"kind": label})
    reply = {"stop_reason": stop, "content": [{"type": "text", "text": text}]}
    return {"custom_id": name, "result": {"type": kind, "message": reply}}


def test_every_request_has_an_id_of_its_own():
    pile = [sort_batch.request(*one) for one in sort_batch.messages().items()]
    assert len({one["custom_id"] for one in pile}) == len(pile) == 400


def test_answers_find_their_message_in_any_order():
    mixed = [_result("S-2", label="refund"), _result("S-1", label="wifi")]
    read_batch.results = lambda: mixed
    assert read_batch.kind(read_batch.by_id()["S-1"]) == "wifi"


def test_succeeded_is_no_answer_yet():
    assert read_batch.kind(_result("S-1", stop="refusal")) == "refusal"
    assert read_batch.kind(_result("S-1", kind="expired")) == "expired"
