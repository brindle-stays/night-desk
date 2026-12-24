"""The choices of the Night Desk, all in one place."""
from pathlib import Path

VERSION = "v5"
FOLDER = Path(__file__).parent

MODEL = "claude-sonnet-5-5"
SECOND_MODEL = "claude-haiku-5-5"     # when the first one can't answer
THINKING = {"type": "between_tools"}  # no long thinking before the first word
EFFORT = None                         # None: the model's own default
MAX_TOKENS = 1_000                    # room for one reply
MAX_ROUNDS = 12                       # a loop needs an end

STREAM = False                        # ask.py --stream turns it on
CACHE = True                          # what is read from the cache isn't counted
AT_ONCE = 40                          # messages in work; capacity.py says why
GIVE_UP_AFTER = 1_800                 # seconds until the small, honest answer

RULES_INDEX = "whole-context"         # made by make_index.py

# trace_case.py turns both on, to have more than one program and model in a case.
HOME_FINDER = False                   # ask the program home_finder.py for homes
HELPER = False                        # a small model checks a home before a move

TODAY = "2027-03-15"
DESK_OPENS = 22                       # the day desk goes home at 22:00


def for_claude(system, tools, messages):
    """The parts that every request to Claude has in common."""
    request = {
        "model": MODEL,
        "max_tokens": MAX_TOKENS,
        "thinking": THINKING,
        "system": system,
        "tools": tools,
        "messages": messages,
    }
    if EFFORT:
        request["output_config"] = {"effort": EFFORT}
    if CACHE:
        keep = {"type": "ephemeral"}
        request["system"] = [{"type": "text", "text": system, "cache_control": keep}]
        request["cache_control"] = keep  # and the talk, as far as it has come
    return request
