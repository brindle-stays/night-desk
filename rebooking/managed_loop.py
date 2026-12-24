"""Harness 3: Claude Managed Agents. Anthropic runs the loop and keeps the events.

python rebooking/managed_loop.py setup     once: makes the agent and its environment
python rebooking/managed_loop.py           one session
"""
import json
import sys

import desk_folder  # noqa: F401
import anthropic

import clock
import prices
import settings
from rebooking import night, small_task as task

IDS = settings.FOLDER / "rebooking" / "managed_ids.json"  # yours; it stays with you
AN_HOUR = 8  # cents for an active hour of a session, besides the tokens
beta = anthropic.Anthropic().beta


def setup():
    agent = beta.agents.create(
        name="night-desk", model=settings.MODEL, system=task.SYSTEM,
        tools=[{"type": "custom", "name": "look_up_booking", "description": task.ABOUT,
                "input_schema": task.FORM}])
    place = beta.environments.create(
        name="night-desk", config={"type": "cloud", "networking": {"type": "limited"}})
    IDS.write_text(json.dumps({"agent": agent.id, "environment_id": place.id}), "utf-8")
    print(f"agent, version {agent.version}, and environment are made")


def talk(session):
    """We send events and read events. The tool still runs here, on our side."""
    answer = ""
    with beta.sessions.events.stream(session) as stream:
        send(session, {"type": "user.message", "content": text(task.ASK)})
        for event in stream:
            if event.type == "agent.message":
                answer = "".join(part.text for part in event.content)
            elif event.type == "agent.custom_tool_use":
                send(session, {"type": "user.custom_tool_result",
                               "custom_tool_use_id": event.id,
                               "content": text(task.look_up_booking(**event.input))})
            elif event.type == "session.status_idle":
                if event.stop_reason.type != "requires_action":
                    return answer


def send(session, event):
    beta.sessions.events.send(session, events=[event])


def text(words):
    return [{"type": "text", "text": words}]


def cost(used):
    stored = sum((used.get("cache_creation") or {}).values())
    tokens = used | {"cache_creation_input_tokens": stored}
    session = used.get("active_seconds", 0) / 3600 * AN_HOUR
    return prices.tokens_in(tokens), prices.cents(settings.MODEL, tokens) + session


def main():
    if sys.argv[1:] == ["setup"]:
        return setup()
    night.in_memory()
    start = clock.now()
    session = beta.sessions.create(**json.loads(IDS.read_text("utf-8")))
    answer = talk(session.id)
    seconds = clock.now() - start
    events = len(list(beta.sessions.events.list(session.id)))
    tokens, cents = cost(beta.sessions.retrieve(session.id).usage.to_dict())
    task.show(answer, "at Anthropic", f"{events} events in a session at Anthropic",
              tokens, seconds, cents, "our side for our tools, a policy for theirs")


if __name__ == "__main__":
    main()
