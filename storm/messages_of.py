"""What was written about one booking? python storm/messages_of.py BR-4471 --minute 8

--minute 8 shows only what came between 22:08 and 22:09.
"""
import argparse
import json
import textwrap
from pathlib import Path

STORM = Path(__file__).parent / "friday.jsonl"
WHO = {"guest": "the guest's app", "machine": "a program of the owner"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("booking")
    parser.add_argument("--minute", type=int, help="only this minute after 22:00")
    asked = parser.parse_args()
    for line in STORM.read_text(encoding="utf-8").splitlines():
        one = json.loads(line)
        minute, second = divmod(one["at"], 60)
        if one["booking"] != asked.booking or asked.minute not in (None, minute):
            continue
        print(f"22:{minute:02}:{second:02}  from {WHO[one['sender']]}")
        print(textwrap.indent(textwrap.fill(one["text"], 66), " " * 10) + "\n")


if __name__ == "__main__":
    main()
