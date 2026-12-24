"""A case is one message and all that happened to it, saved as a file."""
import json

import clock
import prices
import settings

FOLDER = settings.FOLDER / "cases"
saving = True  # the storm replay keeps its cases in memory


def open_case(message):
    """Start the record of one message."""
    return {
        "id": message["id"],
        "version": settings.VERSION,
        "message": message,
        "opened": clock.now(),
        "calls": [],
        "trouble": [],   # every failed try: its kind, and how long we waited
        "steps": [],     # the steps of the ladder that were taken
        "changes": {},   # what these steps changed in the request
        "small": None,   # why the guest got only the small, honest answer
        "answer": None,
    }


def add_call(case, request, reply, seconds):
    """Write down one request to Claude and what came back."""
    usage = reply.usage.to_dict()
    case["calls"].append({
        "request": {**request, "messages": list(request["messages"])},
        "reply": reply.to_dict(),
        "request_id": reply._request_id,
        "model": reply.model,
        "stop_reason": reply.stop_reason,
        "usage": usage,
        "ms": round(seconds * 1000),
        "cents": prices.cents(reply.model, usage),
    })
    save(case)


def close(case, answer):
    """The guest has an answer: finish the record."""
    case["answer"] = answer
    case["seconds"] = clock.now() - case["opened"]
    save(case)
    return case


def cents(case):
    """What the whole case cost."""
    return sum(call["cents"] for call in case["calls"])


def save(case):
    """After every step, so that a crash leaves the steps before it."""
    if saving:
        text = json.dumps(case, indent=1, default=lambda block: block.to_dict())
        (FOLDER / f"{case['id']}.json").write_text(text, encoding="utf-8")


def load(name):
    """One saved case. "last" is the newest."""
    files = sorted(FOLDER.glob("*.json"), key=lambda file: file.stat().st_mtime)
    if name != "last":
        files = [FOLDER / f"{name}.json"]
    if not files or not files[-1].exists():
        raise SystemExit(f"There is no saved case: {name}")
    return json.loads(files[-1].read_text(encoding="utf-8"))
