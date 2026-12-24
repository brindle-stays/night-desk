"""The three meters of the Claude API. Checked on 23 December 2026."""
import math

import clock

METERS = ("requests", "input tokens", "output tokens")
TIERS = {  # what an account may use in one minute, for Sonnet 5.5 and 5.6 together
    "start": (4_000, 2_000_000, 400_000),
    "build": (10_000, 5_000_000, 1_000_000),
    "scale": (13_000, 10_000_000, 2_000_000),
}


class Meter:
    """It fills up all the time, and is never fuller than one minute's worth."""

    def __init__(self, name, limit):
        self.name = name
        self.limit = self.left = limit
        self.when = clock.now()

    def refill(self):
        now = clock.now()
        self.left = min(self.limit, self.left + (now - self.when) * self.limit / 60)
        self.when = now

    def seconds_until(self, amount):
        """How long until so much is there. 0 means: go on."""
        self.refill()
        missing = amount - self.left
        return math.ceil(missing * 60 / self.limit) if missing > 0 else 0

    def take(self, amount):
        self.left -= amount


def of_tier(tier):
    """Three full meters."""
    return {name: Meter(name, limit) for name, limit in zip(METERS, TIERS[tier])}


def headers(meters):
    """The state of the meters, as every reply reports it."""
    lines = {}
    for meter in meters.values():
        name = f"anthropic-ratelimit-{meter.name.replace(' ', '-')}"
        lines[f"{name}-limit"] = str(meter.limit)
        lines[f"{name}-remaining"] = str(max(0, round(meter.left)))
    return lines
