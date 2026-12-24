"""Print one case: python show_case.py last   or   python show_case.py last 2"""
import sys

import casebook
import prices


def show_all(case):
    """One line for each request."""
    print(f"Case {case['id']}, booking {case['message']['booking']}, "
          f"desk {case['version']}, {case['calls'][0]['model']}")
    for number, call in enumerate(case["calls"][:9], start=1):
        came_in = prices.tokens_in(call["usage"])
        went_out = call["usage"]["output_tokens"]
        print(f"{number}  {call['stop_reason']:<9} {tools_of(call):<27.27} "
              f"{came_in:>6,} in {went_out:>5,} out "
              f"{call['ms'] / 1000:>4.1f} s {call['cents']:>5.2f} cents")
    print(f"All {len(case['calls'])} requests: {casebook.cents(case):.1f} cents")


def show_one(case, number):
    """Everything about one request."""
    call = case["calls"][number - 1]
    print(f"Request {number} of case {case['id']}")
    for name in ("request_id", "model", "stop_reason"):
        print(f"{name}: {call[name]}")
    for name in ("input_tokens", "cache_creation_input_tokens",
                 "cache_read_input_tokens", "output_tokens"):
        print(f"{name}: {call['usage'][name]:,}")
    print(f"time: {call['ms']:,} ms")
    print(f"price: {call['cents']:.2f} cents")
    print(f"tools: {tools_of(call)}")


def tools_of(call):
    """The names of the tools that Claude asked for, each with how often."""
    names = [b["name"] for b in call["reply"]["content"] if b["type"] == "tool_use"]
    counted = [
        f"{name} x{names.count(name)}" if names.count(name) > 1 else name
        for name in dict.fromkeys(names)
    ]
    return ", ".join(counted) or "answer to the guest"


if __name__ == "__main__":
    chosen = casebook.load(sys.argv[1] if len(sys.argv) > 1 else "last")
    if len(sys.argv) > 2:
        show_one(chosen, int(sys.argv[2]))
    else:
        show_all(chosen)
