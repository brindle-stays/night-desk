"""What we keep of a case: numbers always, words only with a reason and an end date.

python record.py last                                 keep the numbers of the last case
python record.py last --words "complaint" --days 14   keep the words, too, for a while
python record.py clean [--on 2027-03-01]              throw away what is past its date
"""
import argparse
import json
from datetime import date, timedelta

import casebook
import settings
import span_file
import tracing

FOLDER = settings.FOLDER / "records"
NUMBERS, WORDS = FOLDER / "numbers.jsonl", FOLDER / "words"
# Only what stands here is kept. A new field stays out until somebody decides.
KEEP = (
    "desk.case", "desk.booking", "desk.owner", "desk.result", "gen_ai.tool.name",
    "gen_ai.response.model", "anthropic.message.stop_reason", "anthropic.request.id",
    "gen_ai.usage.input_tokens", "gen_ai.usage.output_tokens", "error.type",
    "gen_ai.usage.cache_read.input_tokens", "gen_ai.usage.cache_write.input_tokens",
)


def keep_numbers(trace):
    """Every step with its time and its result, and none of the words."""
    spans = span_file.read(tracing.FOLDER, trace)
    steps = [{name: span[name] for name in ("name", "program", "start", "ms", "ok")}
             | {key: span["fields"][key] for key in KEEP if key in span["fields"]}
             for span in spans]
    write(NUMBERS, {"trace": trace, "steps": steps}, "a")
    print(f"kept: {len(steps)} steps as numbers")


def keep_words(case, reason, days):
    until = date.fromisoformat(settings.TODAY) + timedelta(days=days)
    write(WORDS / f"{case['id']}.json", {
        "case": case["id"], "reason": reason, "until": str(until),
        "message": case["message"]["text"], "answer": case["answer"]}, "w")
    print(f"kept: message and answer until {until}, because: {reason}")


def clean(day):
    for file in sorted(WORDS.glob("*.json")):
        kept = json.loads(file.read_text(encoding="utf-8"))
        late = kept["until"] < day
        what = "deleted" if late else "stays"
        print(f"{kept['case']}: until {kept['until']}, {what}")
        if late:
            file.unlink()


def write(file, content, mode):
    WORDS.mkdir(parents=True, exist_ok=True)
    with open(file, mode, encoding="utf-8") as out:
        out.write(json.dumps(content) + "\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("what", help="last, the ID of a case, or clean")
    parser.add_argument("--words", metavar="REASON")
    parser.add_argument("--days", type=int, default=14)
    parser.add_argument("--on", default=settings.TODAY)
    asked = parser.parse_args()
    if asked.what == "clean":
        return clean(asked.on)
    case = casebook.load(asked.what)
    keep_numbers(case["trace"])
    if asked.words:
        keep_words(case, asked.words, asked.days)


if __name__ == "__main__":
    main()
