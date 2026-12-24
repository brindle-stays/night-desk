"""Where did the tokens of one case go? python spend_of_case.py [trace number]

Without a number it takes the last case. It reads the spans in the folder `spans`.
"""
import sys

import prices
import span_file
import tracing

MODEL_CALL = "anthropic.messages.create"
IN, OUT = "gen_ai.usage.input_tokens", "gen_ai.usage.output_tokens"
READ = "gen_ai.usage.cache_read.input_tokens"
WRITE = "gen_ai.usage.cache_write.input_tokens"


def usage(span):
    """In a span, the input holds all three kinds. The bill wants them apart."""
    fields = span["fields"]
    read, write = fields.get(READ, 0), fields.get(WRITE, 0)
    return {"input_tokens": fields[IN] - read - write,
            "cache_creation_input_tokens": write, "cache_read_input_tokens": read,
            "output_tokens": fields[OUT]}


def model_calls(spans):
    return [span for span in spans
            if span["name"] == MODEL_CALL and IN in span["fields"]]


def cents(spans):
    """Only the model calls cost money."""
    return sum(prices.cents(span["fields"]["gen_ai.response.model"], usage(span))
               for span in model_calls(spans))


def show(spans):
    counted = [span for span in spans if IN in span["fields"]]
    everything = sum(span["fields"][IN] for span in counted)
    calls = model_calls(spans)
    print(f"tokens in, all {len(counted)} spans with a count:  {everything:>8,}")
    print(f"tokens in, the {len(calls)} model calls only:    "
          f"{sum(span['fields'][IN] for span in calls):>8,}\n")
    print("call  model              new  stored  read again    out   cents")
    for number, span in enumerate(calls, start=1):
        part, model = usage(span), span["fields"]["gen_ai.response.model"]
        print(f"{number:>4}  {model:<17} {part['input_tokens']:>5,}  "
              f"{part['cache_creation_input_tokens']:>6,}  "
              f"{part['cache_read_input_tokens']:>10,} {part['output_tokens']:>5,}  "
              f"{prices.cents(model, part):>6.2f}")
    print(f"\nthis case: {cents(spans):.2f} cents")


if __name__ == "__main__":
    spans = span_file.read(tracing.FOLDER)
    cases = [span["trace"] for span in spans if "desk.case" in span["fields"]]
    chosen = sys.argv[1] if len(sys.argv) > 1 else cases[-1]
    show([span for span in spans if span["trace"].startswith(chosen)])
