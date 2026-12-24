"""Send the cases of the hunt to the viewer: python hunt/send_traces.py

Each trace is a copy of one of two real cases: one that helped, and one of the kind
that did not. Number, time, booking and owner are the ones of the made-up night.
"""
import json

from bad_night import HERE, NIGHT, cases

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.trace.id_generator import RandomIdGenerator

import tracing

REAL = json.loads((HERE / "real_traces.json").read_text(encoding="utf-8"))
GOOD_ONES = 20  # so many cases that helped go along, to compare


class OurNumbers(RandomIdGenerator):
    """The trace gets the number that the case has in night.db."""
    number = 0

    def generate_trace_id(self):
        return self.number


def programs(numbers):
    made = {}
    for name in ("night-desk", "home-finder"):
        provider = TracerProvider(resource=Resource.create({"service.name": name}),
                                  id_generator=numbers)
        exporter = OTLPSpanExporter(tracing.VIEWER)
        provider.add_span_processor(BatchSpanProcessor(exporter, 10_000))
        made[name] = provider
    return made


def send(case, spans, made):
    """One trace, step by step, with the times of the real case."""
    known, own = {}, {"desk.booking": case["booking"], "desk.owner": case["owner"],
                      "desk.case": f"H-{case['number']:04}", "desk.kind": case["kind"]}
    for span in spans:
        start = NIGHT + case["at"] + span["start"]
        parent = known.get(span["parent"])
        fields = span["fields"] | (own if parent is None else {})
        sent = made[span["program"]].get_tracer("night-desk").start_span(
            span["name"], attributes=fields, start_time=int(start * 1e9),
            context=trace.set_span_in_context(parent) if parent else None)
        if not span["ok"]:
            sent.set_status(trace.Status(trace.StatusCode.ERROR))
        known[span["span"]] = sent
    for span in reversed(spans):
        end = NIGHT + case["at"] + span["start"] + span["ms"] / 1000
        known[span["span"]].end(int(end * 1e9))


def main():
    night = [case for case in cases() if case["kind"] == "needs another home"]
    failed = [case for case in night if case["failed_step"] == "move_guest"]
    good = [case for case in night if case["ok"]][-GOOD_ONES:]
    numbers = OurNumbers()
    made = programs(numbers)
    for case in failed + good:
        numbers.number = int(case["trace"], 16)
        send(case, REAL["helped" if case["ok"] else "unfinished"], made)
    for provider in made.values():
        provider.shutdown()
    print(f"sent: {len(failed)} cases that did not help, {len(good)} that did")


if __name__ == "__main__":
    main()
