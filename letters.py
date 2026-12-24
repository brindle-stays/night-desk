"""What the guests got: python letters.py 12     (the letter to guest 12)
                    python letters.py baby   (guests who wrote this word, and the others)
"""
import json
import sys
import textwrap

import promise
import two_hundred


def show(one):
    for text in (f"{one['booking']} wrote: {one['guest']}", one["letter"]):
        print("\n".join(textwrap.wrap(" ".join(text.split()), 84)), end="\n\n")


def compare(answers, word):
    """How many are without a good answer, with this word and without it?"""
    for name, has in ((f'wrote "{word}"', True), ("all the others", False)):
        group = [one for one in answers if (word in one["guest"].lower()) == has]
        bad = sum(not promise.kept(one) for one in group)
        print(f"{name:<16} {bad} of {len(group)} without a good answer")


def main():
    answers = json.loads(two_hundred.FILE.read_text(encoding="utf-8"))["answers"]
    asked = sys.argv[1] if len(sys.argv) > 1 else "1"
    if asked.isdigit():
        return show(answers[int(asked) - 1])
    compare(answers, asked)


if __name__ == "__main__":
    main()
