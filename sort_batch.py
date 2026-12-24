"""Sort last season's messages as one batch: python sort_batch.py try|send|look|fetch"""
import asyncio
import json
import sys

import anthropic
import prices
import settings

MODEL = "claude-haiku-5-5"
KINDS = ["wifi", "door code", "late arrival", "something broken",
         "house rules", "refund", "other"]
ONE_KIND = {"type": "object", "properties": {"kind": {"enum": KINDS}},
            "required": ["kind"], "additionalProperties": False}
PILE = settings.FOLDER / "last_season"
NOTE, ANSWERS = PILE / "batch.txt", PILE / "answers.jsonl"


def messages():
    """Every hundredth message of last season: its ID and its text."""
    with open(PILE / "one_percent.jsonl", encoding="utf-8") as file:
        return {one["id"]: one["text"] for one in map(json.loads, file)}


def question(text):
    """What we ask about one message. The answer is one of seven kinds."""
    return {
        "model": MODEL, "max_tokens": 200, "thinking": {"type": "disabled"},
        "system": "Sort a guest's message. House rules: what is allowed, when, where.",
        "messages": [{"role": "user", "content": text}],
        "output_config": {"format": {"type": "json_schema", "schema": ONE_KIND}},
    }


def request(name, text):
    """One entry of the batch: our own ID, and the same question as always."""
    return {"custom_id": name, "params": question(text)}


async def ask_one(claude):
    """One message the normal way, before thousands go out."""
    text = list(messages().values())[1]
    reply = await claude.messages.create(**question(text))
    dollars = prices.cents(MODEL, reply.usage.to_dict()) / 100 * 40_000
    print(f"message: {text}\nanswer:  {reply.content[0].text}")
    print(f"tokens:  {reply.usage.input_tokens} in, {reply.usage.output_tokens} out")
    print(f"40,000 like this: ${dollars:.2f}, as a batch ${dollars / 2:.2f}")


async def send(claude):
    pile = [request(name, text) for name, text in messages().items()]
    batch = await claude.messages.batches.create(requests=pile)
    NOTE.write_text(batch.id, encoding="utf-8")
    print(f"sent {len(pile)} messages as one batch\nits name: {batch.id}")


async def look(claude):
    batch = await claude.messages.batches.retrieve(NOTE.read_text(encoding="utf-8"))
    print(f"status: {batch.processing_status}")
    for name, count in batch.request_counts.to_dict().items():
        print(f"{count:>5}  {name}")
    if batch.ended_at:
        print(f"it took {(batch.ended_at - batch.created_at).seconds} seconds")


async def fetch(claude):
    """Write all results to a file: Anthropic keeps them for 29 days."""
    results = await claude.messages.batches.results(NOTE.read_text(encoding="utf-8"))
    lines = [one.to_json(indent=None) async for one in results]
    ANSWERS.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(lines)} results are in last_season/answers.jsonl")


async def main(step):
    async with anthropic.AsyncAnthropic() as claude:
        await {"try": ask_one, "send": send, "look": look, "fetch": fetch}[step](claude)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
