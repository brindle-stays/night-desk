"""One message through the Night Desk, with a span for every step: python trace_case.py

First start the viewer (python view.py) and the home finder (python home_finder.py).
--lose-number   forget to pass the number of the case on to the home finder
--saved         play Claude's answers from a file: no key, no cost
--words         put the words of guest and desk into the spans, too
"""
import asyncio
import sys

import httpx2
from anthropic import AsyncAnthropic
from opentelemetry.propagate import inject

import ask
import ask_finder
import desk
import saved_case
import settings
import tracing


def set_up(lose_number=False):
    """The home finder and the helper take part, so there is more to follow."""
    ask_finder.inject = (lambda headers: None) if lose_number else inject
    settings.HOME_FINDER = settings.HELPER = True


def taken(flag):
    """Our own flags go no further: ask.py reads the rest."""
    if flag not in sys.argv:
        return False
    sys.argv.remove(flag)
    return True


def play_saved():
    """Claude's answers come from a file. What we do with them is done anew."""
    answers = saved_case.SavedAnswers()
    desk.claude = AsyncAnthropic(api_key="none", max_retries=0,
                                 http_client=httpx2.AsyncClient(transport=answers))
    print(f"Saved run of {answers.day}: Claude's answers are played again, free")


async def main():
    lose, words, saved = map(taken, ("--lose-number", "--words", "--saved"))
    provider = tracing.start("night-desk")
    if not tracing.viewer_runs():
        print("The viewer isn't running (python view.py): spans go to a file only.")
    set_up(lose)
    if saved:
        play_saved()
    if words:  # the SDK leaves them out unless somebody asks for them
        desk.claude = desk.claude.with_options(
            open_telemetry={"traces": {"content_mode": "content"}})
    await ask.main()
    provider.shutdown()  # sends what is still waiting


if __name__ == "__main__":
    asyncio.run(main())
