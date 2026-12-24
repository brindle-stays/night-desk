"""The board shows what is in the files of the runs, and its words fit the limits."""
import board

REPLAY = {"answered_in_time": 2_900, "outside_at_midnight": 0, "paid_twice": 180,
          "codes_given_away": 0}
SAMPLE = {"with_source": 1, "rules": 5, "cents_per_solved": 4}


def test_six_numbers_with_their_limits():
    numbers = board.six_numbers(REPLAY, SAMPLE)
    assert [one[1] for one in numbers] == ["2,900", "0", "$180", "1 of 5", "0",
                                           "10.0 cents"]
    assert [one[3] for one in numbers] == [True, True, False, False, True, True]


def test_the_runs_are_there():
    for name in ("v1", "v2", "v1-build", "v2-build"):
        assert len(board.run(name)["waiting"]) == 120
