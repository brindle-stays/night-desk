"""The evening as it was when the question was put aside: python rebooking/evening.py

It sets everything back to that moment, so that one question can get several answers.
"""
import shutil

import desk_folder  # noqa: F401

from rebooking import card, night

KEPT = night.RUN / "evening"


def keep():
    """Copy what lies on the disk: the bookings, the record and the question."""
    shutil.rmtree(KEPT, ignore_errors=True)
    KEPT.mkdir()
    for file in night.RUN.glob("*.*"):
        shutil.copy(file, KEPT)


def back():
    for file in KEPT.glob("*.*"):
        shutil.copy(file, night.RUN)


if __name__ == "__main__":
    if not KEPT.exists():
        raise SystemExit("No question is waiting. Ask one first: approve.py ask")
    back()
    night.go_on()
    print("Back to 22:40. The question waits again.\n")
    card.show()
