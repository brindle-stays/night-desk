"""Every step of a case is a span, and all spans of one case carry the same number.

The Claude SDK makes a span for each of its calls by itself, as soon as a provider is
there. The case, the tools and the helpers are ours, so we make their spans here.
"""
import json
import socket
from contextlib import contextmanager

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, SimpleSpanProcessor

import settings
from span_file import SpanFile

VIEWER = "http://localhost:4318/v1/traces"  # where Jaeger listens for spans
PORT = 4318
FOLDER = settings.FOLDER / "spans"
on = False  # until somebody starts it


def start(program, viewer=None):
    """Once for each program, before its first step."""
    global on
    on = True
    provider = TracerProvider(resource=Resource.create({"service.name": program}))
    provider.add_span_processor(SimpleSpanProcessor(SpanFile(FOLDER, program)))
    if viewer_runs() if viewer is None else viewer:
        provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(VIEWER)))
    trace.set_tracer_provider(provider)
    return provider


def viewer_runs():
    """Somebody listens for spans on this computer."""
    with socket.socket() as line:
        line.settimeout(0.5)
        return line.connect_ex(("localhost", PORT)) == 0


@contextmanager
def step(name, **fields):
    """One timed step. What starts inside it becomes its child."""
    fields = {key.replace("__", "."): value for key, value in fields.items()}
    tracer = trace.get_tracer("night-desk")
    with tracer.start_as_current_span(name, attributes=fields) as span:
        yield span


def case_number():
    """The number of the trace that we are in, as the viewer shows it."""
    return f"{trace.get_current_span().get_span_context().trace_id:032x}"


def failed(span, kind):
    """A step can fail without an exception: a tool that answers with an error."""
    span.set_attribute("error.type", kind)
    span.set_status(trace.Status(trace.StatusCode.ERROR))


def tool_step(run):
    """Put a span around `tools.run`. The tools themselves don't know about it."""
    async def traced(name, values):
        if not on:
            return await run(name, values)
        with step(f"execute_tool {name}", gen_ai__operation__name="execute_tool",
                  gen_ai__tool__name=name) as span:
            result = await run(name, values)
            words = result if isinstance(result, str) else ""  # or pieces
            if words.startswith("{") and "error" in json.loads(words):
                failed(span, "tool_error")
            return result
    return traced
