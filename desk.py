"""The Night Desk: a guest's message goes in, an answer comes out."""
from anthropic import AsyncAnthropic

import breaker
import casebook
import clock
import failures
import ladder
import limits
import retry
import settings
import stream
import whole_case
from intake import describe
from line import Line
from rebooking.memory_pages import HANDBOOK  # and what earlier nights wrote down
from replies import run_tools, text_of
from tool_list import TOOL_LIST

claude = AsyncAnthropic(max_retries=0)  # retry.py does it: 4 tries, and not 4 x 3
line = Line(settings.AT_ONCE)


@whole_case.follow
async def handle(message):
    """Wait for a turn, then answer. What passes by itself gets another turn."""
    case = casebook.open_case(message)
    while True:
        await breaker.of(settings.MODEL).until_it_may_work()
        await limits.until_there_is_room()
        if not await line.turn(message):
            return ladder.push_back(case)
        try:
            return await answer(message, case)
        except failures.Failed as failure:
            kind = failure.kind
        finally:
            line.done()
        too_late = clock.now() - case["opened"] > settings.GIVE_UP_AFTER
        if too_late or not failures.PASSES[kind]:
            return ladder.small_answer(case, kind)


async def answer(message, case=None):
    """Ask Claude, run the tools it asks for, and ask again until it is done."""
    case = case or casebook.open_case(message)
    case["steps"], case["changes"] = [], {}  # each turn begins at the top of the ladder
    talk = [{"role": "user", "content": describe(message)}]

    for _ in range(settings.MAX_ROUNDS):
        reply = await ask_claude(case, talk)
        talk.append({"role": "assistant", "content": reply.content})
        if reply.stop_reason != "tool_use":
            break
        talk.append({"role": "user", "content": await run_tools(reply)})
    else:  # out of rounds, and still no words for the guest
        return ladder.small_answer(case, "too many rounds")
    return casebook.close(case, text_of(reply))


async def ask_claude(case, talk):
    """One reply that can be used. If it can't, the ladder changes the request."""
    while True:
        request = settings.for_claude(HANDBOOK, TOOL_LIST, talk) | case["changes"]
        start = clock.now()
        try:
            reply = await retry.with_retry(send, request, case["trouble"])
            casebook.add_call(case, request, reply, clock.now() - start)
            kind = failures.of_reply(reply)
        except failures.Failed as failure:
            kind = failure.kind
        if not kind:
            return reply
        ladder.step_down(case, kind)


async def send(request):
    """One request to Claude, and a look at the meters that come with the reply."""
    if settings.STREAM:
        return await stream.whole_reply(claude, request)
    raw = await claude.messages.with_raw_response.create(**request)
    limits.note(raw.headers)
    return await raw.parse()
