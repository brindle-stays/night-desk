"""Find a case again in our record, without a word of the guest.

python find_case.py BR-3309
"""
import json
import sys

import record

TOKENS, STOP = "gen_ai.usage.input_tokens", "anthropic.message.stop_reason"


def find(booking):
    """All kept cases of one booking, each as a list of steps."""
    lines = record.NUMBERS.read_text(encoding="utf-8").splitlines()
    cases = [json.loads(line)["steps"] for line in lines]
    return [steps for steps in cases if steps[0].get("desk.booking") == booking]


def show(steps):
    print(f"case {steps[0]['desk.case']}, {len(steps)} steps")
    print("     time  result  step                            tokens in  stop reason")
    for step in steps:
        tokens = f"{step[TOKENS]:,}" if TOKENS in step else ""
        print(f"{step['ms']:>6,.0f} ms  {'ok' if step['ok'] else 'failed':<6}  "
              f"{step['name']:<31} {tokens:>9}  {step.get(STOP, '')}".rstrip())


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("Which booking? python find_case.py BR-3309")
    for found in find(sys.argv[1]):
        show(found)
