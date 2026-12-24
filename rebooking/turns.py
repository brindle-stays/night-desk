"""The turns of a talk, in the form that the API wants them."""


def user(text):
    return {"role": "user", "content": [{"type": "text", "text": text}]}


def desk(text):
    return {"role": "assistant", "content": [{"type": "text", "text": text}]}


def with_marks(messages):
    """After the last two answers: so far the talk is stored in the cache, or read."""
    answers = [one for one in messages if one["content"][-1]["type"] == "text"
               and one["role"] == "assistant"]
    for one in answers[-2:]:
        one["content"][-1]["cache_control"] = {"type": "ephemeral"}
    return messages


def tools(calls, turn):
    """What the desk asked its tools, and what they answered."""
    ids = [f"toolu_{turn}_{number:02}" for number in range(len(calls))]
    asked = [{"type": "tool_use", "id": one, "name": name, "input": values}
             for one, (name, values, _) in zip(ids, calls)]
    answers = [{"type": "tool_result", "tool_use_id": one, "content": text}
               for one, (_, _, text) in zip(ids, calls)]
    return [{"role": "assistant", "content": asked},
            {"role": "user", "content": answers}]
