"""Which meter is empty first in the busiest minute? python capacity.py [--cached]

It needs three things: what one message uses, how many come, and what is allowed.
"""
import argparse
import json
from collections import Counter

import settings

METERS = ("requests", "input tokens", "output tokens")
TIERS = {"start": (4_000, 2_000_000, 400_000),  # allowed in one minute
         "build": (10_000, 5_000_000, 1_000_000)}
STORM = settings.FOLDER / "storm"


def busiest_minute():
    """The most messages that arrive in one minute of the storm."""
    with open(STORM / "friday.jsonl", encoding="utf-8") as file:
        return max(Counter(json.loads(line)["at"] // 60 for line in file).values())


def one_message(cached):
    """The average of the 30 real cases. Input read from the cache isn't counted."""
    file = STORM / "runs" / f"{settings.VERSION}-sample.json"
    sample = json.loads(file.read_text(encoding="utf-8"))
    counted = 1 - sample["from_cache"] if cached else 1
    return {
        "requests": sample["calls"],
        "input tokens": sample["input"] * counted,
        "output tokens": sample["output"],
    }, sample["seconds"]


def used(message, messages, allowed):
    """The share of each meter that so many messages in one minute take."""
    return {meter: messages * message[meter] / allowed[meter] for meter in METERS}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cached", action="store_true", help="with the prompt cache")
    parser.add_argument("--seconds", type=float, help="how long one message takes")
    parser.add_argument("--tier", choices=TIERS, default="start")
    asked = parser.parse_args()
    allowed = dict(zip(METERS, TIERS[asked.tier]))
    message, seconds = one_message(asked.cached)
    seconds = asked.seconds or seconds
    messages = busiest_minute()
    shares = used(message, messages, allowed)
    first = max(shares, key=shares.get)

    print(f"{messages} messages in the busiest minute")
    for meter, share in shares.items():
        needed = messages * message[meter]
        print(f"{meter:<14} {message[meter]:>8,.0f} a message  "
              f"{needed:>10,.0f} of {allowed[meter]:>10,}  {share:>5.0%}")
    print(f"The first to be empty: {first}. It has room for "
          f"{messages / shares[first]:,.0f} messages a minute.")
    print(f"One message takes {seconds:.0f} seconds, so {messages * seconds / 60:.0f} "
          f"are in work at once. AT_ONCE is {settings.AT_ONCE}.")


if __name__ == "__main__":
    main()
