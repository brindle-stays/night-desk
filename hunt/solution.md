# The hunt: the solution

**1. The alarm (1 minute).** On the board the line leaves zero at 00:20, the minute of the
release. FastFire rings from 00:52: it needs a full enough hour to be sure. The old alarm
counts failed calls. Every call came back with 200, so it stays quiet all night.

**2. The group (3 minutes).** `by_owner` points at Longshore Homes with 43 of the 135 failed
cases. That is only the largest owner: it has the most cases of every sort. `every_field`
compares rates, and one value stands out: cases of the kind `needs another home` fail in
43.8 % of all cases, the next value in 19.3 %. `kind_by_hour` shows the time: 0 % before
midnight, then 50 %, 76 % and 96 %.

**3. The step (4 minutes).** `first_failed` gives trace numbers. Open one:

- Red are the case itself and `execute_tool move_guest`, several times. All else looks fine.
- Inside `move_guest` stands the helper `check-home` with one model call. It isn't red: 200.
- Open that call. The tab GenAI shows `gen_ai.request.max_tokens` 25 and 25 tokens of output.
  The tab Details has `anthropic.message.stop_reason`: `max_tokens`. The answer was cut.

So half a JSON object came back, `move_guest` couldn't read it and gave an error, and the
desk tried again and again. In the end it told the family politely that it has no home for
them. Now open a case that helped: the same call has a limit of 300 and ends with `end_turn`.

**The cause:** the release lowered the room for the helper's answer from 300 to 25 tokens,
to save money (`ROOM` in `check_home.py`).

**4. What to change (2 minutes).** Set it back, then make it visible: a cut answer of a helper
is a failure of that step, so its span has to turn red there and not one level higher. The
check that would have stopped the release: one case of each kind has to end with `helped`
before a new version answers guests.
