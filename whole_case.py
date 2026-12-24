"""The first span of a case: everything else happens inside it."""
import casebook
import outcome
import tracing

PAGE = ("http://localhost:16686/trace/{}?uiEmbed=v0"
        "&uiTimelineHideMinimap=1&uiTimelineHideSummary=1")


def start_if_watched():
    """The plain desk: with a viewer every case is traced, without one none is."""
    if not tracing.on and tracing.viewer_runs():
        tracing.start("night-desk", viewer=True)


def follow(plain):
    """Around `desk.handle`. While nobody traces, it only passes the message on."""
    async def handle(message):
        if not tracing.on:
            return await plain(message)
        with tracing.step(
                "invoke_agent night-desk", gen_ai__operation__name="invoke_agent",
                gen_ai__agent__name="night-desk", desk__case=message["id"],
                desk__booking=message["booking"], desk__owner=message["owner"]) as span:
            case = await plain(message)
            add_up(span, case)
            outcome.mark(span, case)
            case["trace"] = tracing.case_number()
            casebook.save(case)  # so the case and its trace can be found together
            print(PAGE.format(case["trace"]) + "\n")
            return case
    return handle


def add_up(span, case):
    """The totals of the desk stand on the case as well, as many tools do it."""
    for name, parts in (("input", ("input_tokens", "cache_creation_input_tokens",
                                   "cache_read_input_tokens")),
                        ("output", ("output_tokens",))):
        span.set_attribute(f"gen_ai.usage.{name}_tokens", sum(
            call["usage"][part] or 0 for call in case["calls"] for part in parts))
