"""Lessons 05-04 to 05-07: the promise, the month, the ten thousand and the hunt."""
import json
import sys
from collections import Counter

import settings

sys.path[:0] = [str(settings.FOLDER / name) for name in ("alarms", "traces", "hunt")]

import bad_night  # noqa: E402
import keep  # noqa: E402
import make_hunt  # noqa: E402
import one_month  # noqa: E402
import one_night  # noqa: E402

import promise  # noqa: E402


def rate(cases):
    cases = list(cases)
    return sum(not case["ok"] for case in cases) / len(cases)


def test_a_success_is_an_answer_that_helped():
    good = {"status": 200, "stop": "end_turn", "seconds": 9}
    assert promise.kept(good)
    for change in ({"stop": "max_tokens"}, {"stop": "refusal"}, {"seconds": 121},
                   {"status": 529}, {"unfinished": True}):
        assert not promise.kept(good | change)


def test_the_budget():
    assert promise.budget(15_000, 99) == 150
    assert round(promise.budget(15_000, 99.5)) == 75


def test_the_month_is_the_same_every_time():
    *_, (_, last) = one_month.samples()
    file = settings.FOLDER / "alarms" / "month_totals.json"
    month = json.loads(file.read_text(encoding="utf-8"))
    assert month["results"] == {key[2]: count for key, count in last.items()
                                if key[0] == "desk_answers_total"}


def test_one_lock_fails_six_times_as_often():
    cases = list(one_night.cases())
    assert len(cases) == 10_000
    guilty = rate(case for case in cases if case["lock"] == one_night.GUILTY)
    others = rate(case for case in cases if case["lock"] != one_night.GUILTY)
    assert 5 < guilty / others < 7.5
    failed = Counter(case["owner"] for case in cases if not case["ok"])
    assert failed.most_common(1)[0][0] == "Longshore Homes"  # only the largest


def test_kept_at_the_end_every_failure_is_there():
    cases = list(one_night.cases())
    failed = sum(not case["ok"] for case in cases)
    late = [(case, keep.at_the_end(case)) for case in cases]
    assert sum(not case["ok"] for case, weight in late if weight) == failed
    weights = sum(weight for _, weight in late if weight)
    assert abs(failed / weights - rate(cases)) < 0.003


def test_the_hunt_starts_with_the_release():
    cases = [case for case in bad_night.cases() if case["kind"] == "needs another home"]
    before = [case for case in cases if case["at"] < bad_night.RELEASE]
    after = [case for case in cases if case["at"] >= bad_night.RELEASE]
    assert rate(before) < 0.03 and rate(after) > 0.75


def test_every_call_of_the_hunt_succeeds():
    *_, (_, last) = make_hunt.counters(list(bad_night.cases()))
    assert last["desk_calls_total", "status", "529"] == 0
    assert last["desk_answers_total", "result", "unfinished"] > 100
