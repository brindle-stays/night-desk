"""One family, from the first message to the open door: python follow.py

It reads the record of the last rebooking. --saved shows a run of 23 December 2026.
"""
import argparse
import json

from rebooking import events, saved


def done(event):
    """A finished step, with what the other side answered."""
    result = event["result"]
    result = json.loads(result) if isinstance(result, str) else result
    if "to" in result:
        return f"moved to {result['to']}"
    if "paid" in result:
        return f"paid back: ${result['paid']}"
    return "the door code is in the app"


WORDS = {
    "message": lambda event: f"Nora Blake writes: {event['text']}",
    "done": done,
    "answer": lambda event: f"the guest has an answer, {event['cents']} cents",
    "asked": lambda event: f"put aside for a person: {event['question']}",
    "waiting": lambda event: f"the process ends, {event['cents']} cents",
    "person": lambda event: f"{event['by']} says {event['answer']}",
    "morning": lambda event: "a new process goes on",
    "resumed": lambda event: "a new process goes on",
}


def show(found):
    """Seconds since the first message, and in the morning the time on the wall."""
    morning = None
    for event in found:
        morning = event.get("at", morning)
        seconds = event["second"] - found[0]["second"]
        when = morning or (f"{seconds} s" if seconds < 600 else "later")
        if event["what"] in WORDS:
            print(f"{when:>6}  {WORDS[event['what']](event)}")
    people = sum(event["what"] == "person" for event in found)
    print(f"\n{sum(event.get('cents', 0) for event in found):.1f} cents, "
          f"{people} decision by a person")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--saved", action="store_true")
    file = saved.FOLDER / "nora.jsonl" if parser.parse_args().saved else events.FILE
    if not file.exists():
        raise SystemExit("No case yet. Start with: python rebook.py")
    show([json.loads(line) for line in file.read_text(encoding="utf-8").splitlines()])


if __name__ == "__main__":
    main()
