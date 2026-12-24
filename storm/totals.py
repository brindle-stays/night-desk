"""What the 30 real cases add up to: numbers 4 and 6 of the board."""


def numbers(cases):
    """The two numbers of the board, and what a message is made of."""
    rules = [case for case in cases if case["message"]["kind"] == "other"]
    calls = [call for case in cases for call in case.get("calls", [])]
    cost = sum(case.get("cents", 0) for case in cases)
    solved = sum(case["solved"] for case in cases)
    read_in = sum(call["usage"]["cache_read_input_tokens"] or 0 for call in calls)
    all_in = read_in + sum(call["usage"]["input_tokens"] + (
        call["usage"]["cache_creation_input_tokens"] or 0) for call in calls)
    return {
        "cases": len(cases), "solved": solved, "cents": cost,
        "cents_per_solved": cost / max(solved, 1),
        "rules": len(rules), "with_source": sum(case["source"] for case in rules),
        "calls": len(calls) / len(cases), "input": all_in / len(cases),
        "from_cache": read_in / all_in,
        "output": sum(call["usage"]["output_tokens"] for call in calls) / len(cases),
        "seconds": sum(case.get("seconds", 0) for case in cases) / len(cases),
    }


def show(name, day, found):
    print(f"{name}: {found['cases']} real cases of {day}, "
          f"{found['cents']:.0f} cents")
    print(f"solved: {found['solved']} of {found['cases']}, "
          f"{found['cents_per_solved']:.1f} cents for each solved case")
    print(f"rule answers with the right source: {found['with_source']} "
          f"of {found['rules']}")
    print(f"one message: {found['calls']:.1f} requests, "
          f"{found['input']:,.0f} tokens in "
          f"({found['from_cache']:.0%} from the cache), "
          f"{found['output']:,.0f} out")
