"""How long is the text that each reader of check_homes.py gets? Counting is free.

python rebooking/how_long.py
"""
import desk_folder  # noqa: F401
from anthropic import Anthropic

from rebooking import agent, night

MODEL = "claude-haiku-5-5"
STEP = 100_000   # above it, this model costs five times as much
READERS = {"one agent": slice(0, 10), "first helper": slice(0, 4),
           "second helper": slice(4, 7), "third helper": slice(7, 10)}


def main():
    night.in_memory()
    homes = night.free_homes()
    towns = sorted({home["town"] for home in homes})
    claude = Anthropic()
    print(f"{len(homes)} manuals, counted for {MODEL}\n")
    for reader, part in READERS.items():
        pages = [home["manual"] for home in homes if home["town"] in towns[part]]
        length = claude.messages.count_tokens(
            model=MODEL, system=agent.brief("reader.md"),
            messages=[{"role": "user", "content": "\n\n".join(pages)}]).input_tokens
        price = "50 cents a million" if length > STEP else "10 cents a million"
        print(f"{reader:<14} {len(pages):>3} manuals {length:>8,} tokens   {price}")


if __name__ == "__main__":
    main()
