"""Keep the spans of a program in a file, too: one line of JSON for each span."""
import json

from opentelemetry.sdk.trace.export import SpanExporter, SpanExportResult


class SpanFile(SpanExporter):
    """spans/<program>.jsonl"""

    def __init__(self, folder, program):
        folder.mkdir(exist_ok=True)
        self.file = folder / f"{program}.jsonl"
        self.program = program

    def export(self, spans):
        with open(self.file, "a", encoding="utf-8") as file:
            for span in spans:
                file.write(json.dumps(self.line(span)) + "\n")
        return SpanExportResult.SUCCESS

    def line(self, span):
        number = span.get_span_context()
        return {
            "trace": f"{number.trace_id:032x}",
            "span": f"{number.span_id:016x}",
            "parent": f"{span.parent.span_id:016x}" if span.parent else None,
            "program": self.program,
            "name": span.name,
            "start": span.start_time / 1e9,
            "ms": round((span.end_time - span.start_time) / 1e6, 1),
            "ok": span.status.status_code.name != "ERROR",
            "fields": dict(span.attributes),
        }


def read(folder, trace=None):
    """All spans of all programs in the order of their start, or those of one trace."""
    lines = [json.loads(line) for file in sorted(folder.glob("*.jsonl"))
             for line in file.read_text(encoding="utf-8").splitlines()]
    lines.sort(key=lambda one: one["start"])
    return [one for one in lines if trace in (None, one["trace"])]
