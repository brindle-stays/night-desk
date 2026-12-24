"""How much room is left on the three meters. python limits.py asks once."""
import asyncio

import clock
import settings

METERS = ("requests", "input-tokens", "output-tokens")
ENOUGH = 0.1  # below a tenth, no new guest is let in
_seen = {}


def note(headers):
    """Every reply says how full the three meters are."""
    for meter in METERS:
        limit = headers.get(f"anthropic-ratelimit-{meter}-limit")
        if limit:
            left = headers[f"anthropic-ratelimit-{meter}-remaining"]
            _seen[meter] = int(limit), int(left), clock.now()


def room():
    """The share that is left of each meter. They fill up again all the time."""
    now = clock.now()
    return {
        meter: min(1.0, left / limit + (now - when) / 60)
        for meter, (limit, left, when) in _seen.items()
    }


def smallest():
    """The meter with the least room decides."""
    rooms = room()
    return min(rooms.values()) if rooms else 1.0


async def until_there_is_room():
    while smallest() < ENOUGH:
        await clock.pause(1)


async def main():
    from anthropic import AsyncAnthropic
    raw = await AsyncAnthropic().messages.with_raw_response.create(
        model=settings.MODEL, max_tokens=10,
        messages=[{"role": "user", "content": "Say yes."}],
    )
    note(raw.headers)
    for meter, (limit, left, _) in _seen.items():
        print(f"{meter:<14} {limit:>11,} a minute   {left:>11,} left")


if __name__ == "__main__":
    asyncio.run(main())
