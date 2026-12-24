"""Who comes next, who has to wait, and who is sent away at once."""
import asyncio

import casebook
import clock
import fast_time
import ladder
import limits
import line


def order(messages, at_once=1):
    """Everybody comes in the same second. In which order do they get their turn?"""
    async def main():
        desk_line, turns = line.Line(at_once), []

        async def one(number, message):
            if await desk_line.turn(message):
                turns.append(number)
                await clock.pause(1)
                desk_line.done()

        await asyncio.gather(*(one(*each) for each in enumerate(messages)))
        return turns

    return fast_time.run(main())


def guest(owner):
    return {"sender": "guest", "owner": owner}


MACHINE = {"sender": "machine", "owner": "Longshore Homes"}


def test_a_small_owner_does_not_wait_behind_a_big_one():
    turns = order([guest("Longshore Homes")] * 20 + [guest("Ruth Keller")])
    assert turns.index(20) <= 2


def test_people_go_first_and_machines_still_get_a_turn():
    turns = order([MACHINE] * 10 + [guest("Ruth Keller")] * 10)
    # The very first one came to an empty desk, so it doesn't count.
    machines = [number < 10 for number in turns[1:11]]
    assert 1 <= sum(machines) <= 3


def test_a_full_lane_says_no_at_once():
    messages = [MACHINE] * (line.LONGEST["machine"] + 50)
    assert len(order(messages)) == line.LONGEST["machine"] + 1  # and one in work


def test_an_owner_with_nobody_in_the_line_gets_in_even_when_it_is_full():
    crowd = [guest("Longshore Homes")] * (line.LONGEST["guest"] + 50)
    late = len(crowd)
    turns = order([*crowd, guest("Ruth Keller")])
    assert late in turns and len(turns) == line.LONGEST["guest"] + 2


def test_who_is_sent_away_hears_when_to_come_again():
    casebook.saving = False
    case = ladder.push_back(casebook.open_case(MACHINE | {
        "id": "test", "booking": "BR-4471", "at": 0}))
    assert case["status"] == 429 and 60 <= case["retry_after"] <= 180
    assert str(case["retry_after"]) in case["answer"]


def test_the_meters_fill_up_again():
    async def main():
        limits._seen.clear()
        limits.note({"anthropic-ratelimit-input-tokens-limit": "5000000",
                     "anthropic-ratelimit-input-tokens-remaining": "0"})
        start = clock.now()
        await limits.until_there_is_room()
        limits._seen.clear()
        return clock.now() - start

    assert 6 <= fast_time.run(main()) <= 7  # a tenth of a minute
