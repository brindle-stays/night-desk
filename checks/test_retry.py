"""When we send again, how long we wait, and when we stop."""
import breaker
import clock
import desk
import dice
import failures
import fast_time
import retry
from fake_claude import bad, good, play

REQUEST = {"model": "claude-sonnet-5-5", "max_tokens": 100,
           "messages": [{"role": "user", "content": "Help."}]}


def send():
    """One call with retries: the kind of its failure, the tries, the seconds."""
    trouble = []

    async def main():
        start, kind = clock.now(), None
        try:
            await retry.with_retry(desk.send, REQUEST, trouble)
        except failures.Failed as failure:
            kind = failure.kind
        return kind, clock.now() - start

    dice.seed(1)
    return *fast_time.run(main()), trouble


def test_an_overload_that_passes():
    asked = play(bad("overload"), bad("overload"), good())
    kind, seconds, trouble = send()
    assert kind is None and len(asked) == 3
    assert [one["kind"] for one in trouble] == ["overload", "overload"]


def test_it_waits_at_least_as_long_as_the_header_says():
    play(bad("limit"), good())
    assert send()[1] >= 3


def test_four_tries_and_no_more():
    asked = play(*[bad("error")] * 9)
    assert send()[0] == "server error" and len(asked) == retry.TRIES


def test_no_second_try_when_the_money_is_gone():
    asked = play(bad("money"), good())
    assert send()[0] == "money" and len(asked) == 1


def test_an_empty_budget_stops_all_retries():
    asked = play(bad("overload"), good())
    retry.budget.left = 0
    assert send()[0] == "overload" and len(asked) == 1


def test_the_breaker_opens_rests_and_tries_one_call():
    async def main():
        fuse = breaker.Breaker()
        for _ in range(breaker.FAILURES):
            assert fuse.lets_through()
            fuse.failed("overload")
        assert not fuse.lets_through()
        await clock.pause(breaker.REST)
        assert fuse.lets_through() and not fuse.lets_through()  # one, as a test
        fuse.worked()
        assert fuse.lets_through()

    fast_time.run(main())


def test_a_limit_does_not_open_the_breaker():
    fuse = breaker.Breaker()
    for _ in range(20):
        fuse.failed("limit")
    assert fuse.state == "closed"
