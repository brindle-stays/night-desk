"""Read the results of the batch: python read_batch.py by-place|by-id|problems|count"""
import json
import sys
from collections import Counter

from sort_batch import ANSWERS, KINDS, messages


def results():
    """All results, in the order in which they came."""
    with open(ANSWERS, encoding="utf-8") as file:
        return [json.loads(line) for line in file]


def by_place():
    """The first result goes to the first message, and so on."""
    return dict(zip(messages(), results()))


def by_id():
    """Each result goes to the message whose ID it carries."""
    return {one["custom_id"]: one for one in results()}


def kind(one):
    """The kind of one message. "Succeeded" only says that a reply came back."""
    result = one["result"]
    if result["type"] != "succeeded":
        return result["type"]  # errored, expired or canceled
    reply = result["message"]
    if reply["stop_reason"] != "end_turn":
        return reply["stop_reason"]  # a refusal, or a cut answer
    return json.loads(reply["content"][0]["text"])["kind"]


def show(found):
    """The first eight messages, each beside the answer it was given."""
    for name, text in list(messages().items())[:8]:
        print(f"{name}  {kind(found[name]):<16}  {text}")
    own = sum(one["custom_id"] == name for name, one in found.items())
    print(f"\nmessages with their own answer: {own} of {len(found)}")


def problems():
    """Every message without a kind, and the reason."""
    for result, number in Counter(one["result"]["type"] for one in results()).items():
        print(f"{number:>4}  {result}")
    for one in results():
        if kind(one) not in KINDS:
            print(f"\n{one['custom_id']}: {kind(one)}")
            if kind(one) == "errored":
                print(one["result"]["error"]["error"]["message"])


def count():
    """What the guests of last season wrote about."""
    for name, number in Counter(map(kind, results())).most_common():
        if name in KINDS:
            print(f"{number:>4}  {name}")


if __name__ == "__main__":
    {"by-place": lambda: show(by_place()), "by-id": lambda: show(by_id()),
     "problems": problems, "count": count}[sys.argv[1]]()
