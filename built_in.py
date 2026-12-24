"""Claude's built-in fallback, tried on two failures: python built_in.py refusal

refusal    the first model declines the message
overload   the first model is too busy
"""
import argparse
import asyncio
import textwrap

import anthropic

import built_in_standin
import settings
from replies import text_of

ASKED = [{"role": "user", "content": "The road is closed. Where can we sleep?"}]


async def ask(claude):
    """One call to Claude, with its built-in fallback switched on."""
    return await claude.beta.messages.create(
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        model=settings.MODEL, max_tokens=settings.MAX_TOKENS, messages=ASKED)


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("failure", choices=("refusal", "overload"))
    failure = parser.parse_args().failure
    claude = anthropic.AsyncAnthropic(
        api_key="none", base_url=built_in_standin.start(failure), max_retries=0)
    print(f"stand-in, {failure} at the first model, fallback switched on\n")
    try:
        reply = await ask(claude)
        left = {"status": 200, "stop reason": reply.stop_reason,
                "answered by": reply.model, "text": text_of(reply)}
    except anthropic.APIStatusError as error:
        left = {"status": error.status_code, "error": error.body["error"]["message"],
                "answered by": "nobody", "text": "(none)"}
    for name, value in {"asked": settings.MODEL, **left}.items():
        print(textwrap.fill(str(value), 86, initial_indent=f"{name:<13}",
                            subsequent_indent=" " * 13))


if __name__ == "__main__":
    asyncio.run(main())
