"""The only file that rolls dice. With a seed, every run rolls the same numbers."""
import random

_dice = random.Random()


def seed(number):
    """For tests and the storm replay. A live service never calls this."""
    _dice.seed(number)
    random.seed(number)  # the SDK rolls these for the waits between its own retries


def between(low, high):
    """A number between low and high."""
    return low + (high - low) * _dice.random()


def happens(share):
    """True in this share of all rolls: 0.25 is one in four."""
    return _dice.random() < share
