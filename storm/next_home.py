"""When a home is taken at the last moment: the next one from the list, then a new list.

The one thing that no recording can know, because it depends on all the other guests.
"""
EXTRA = "toolu_extra"


def is_needed(results, calls):
    """The last move failed, or the new list has just arrived."""
    if not results or not calls:
        return False
    taken = "is not free tonight" in str(results[-1].get("error"))
    new_list = calls[-1]["id"].startswith(EXTRA) and "homes" in results[-1]
    return taken or new_list


def reply(booking, results, calls):
    """Move the guest to the next home that nobody has tried yet."""
    tried = {call["input"]["home"] for call in calls if call["name"] == "move_guest"}
    left = [home for home in found(results) if home not in tried]
    if left:
        name, values = "move_guest", {"booking": booking, "home": left[0]}
    else:
        name, values = "find_home", {
            "night": "2027-02-12", "near": results[0]["home"], "needs": []}
    call = {"type": "tool_use", "id": f"{EXTRA}_{len(calls)}", "name": name,
            "input": values}
    return {"content": [call], "stop_reason": "tool_use", "output": 120, "ms": 1_700}


def found(results):
    """All homes of all lists in this talk, each once."""
    names = [home["home"] for one in results for home in one.get("homes", [])]
    return list(dict.fromkeys(names))
