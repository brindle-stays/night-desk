"""Play the storm hour against the Night Desk: python storm/replay.py

The desk's own code answers 3,000 messages. Claude is a stand-in here, so it costs
nothing, and the clock jumps, so an hour takes seconds. `--project ../v1` plays
another version, `--set CACHE=False` changes one setting.
"""
import gc
import hashlib
import json
import time

from project import command_line, messages, write

asked = command_line(tier=("start", "build", "scale"), first=3_000,
                     dry="write no file")

import fast_time  # noqa: E402  (what follows comes from the chosen version)
from storm import night  # noqa: E402


WORDS = {"RateLimitError": "limit", "OverloadedError": "overload",
         "max_tokens": "cut answer"}


def in_words(failures):
    """Why messages have no real answer, the most frequent reason first."""
    ordered = sorted(failures.items(), key=lambda one: -one[1])
    return ", ".join(f"{WORDS.get(name, name)} {count:,}"
                     for name, count in ordered) or "none"


def show(found, seconds):
    empty = [(left, name, one["minute"]) for one in found["minutes"]
             for name, left in one["left"].items()]
    left, name, minute = min(empty)
    print(f"replay, {asked.name}: {found['messages']:,} messages, {found['calls']:,} "
          f"calls to the stand-in, {seconds:.1f} seconds")
    print(f"1  answered inside two minutes    {found['answered_in_time']:,}")
    print(f"2  guests outside at midnight     {found['outside_at_midnight']:,}")
    print(f"3  money paid twice               ${found['paid_twice']:,}")
    print(f"5  door codes given away          {found['codes_given_away']}")
    print(f"answered late {found['answered_late']:,}, only the small answer "
          f"{found['small_answers']:,}, no real answer {found['no_real_answer']:,}")
    print(f"without a real answer, by reason: {in_words(found['failures'])}")
    print(f"lowest meter: {name}, {left:.0%} left at 22:{minute:02}")


def main():
    gc.disable()  # an hour fits into the memory, and tidying up takes seconds
    start = time.perf_counter()
    storm = messages()[:asked.first]
    claude = night.set_the_scene(storm, asked.tier)
    result = fast_time.run(night.night(storm, claude))
    if not asked.dry:
        write("runs", asked.name, result)
    show(result, time.perf_counter() - start)
    text = json.dumps(result, sort_keys=True)
    print(f"result {hashlib.sha256(text.encode()).hexdigest()[:16]}")


if __name__ == "__main__":
    main()
