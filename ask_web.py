"""Ask what no rule book can know: Claude searches the web, but only on our list.

python ask_web.py                      the list holds the site of the city
python ask_web.py --sites weather.gov  the answer isn't on this list
python ask_web.py --saved              the last saved run, for free
"""
import argparse
import asyncio
import json
import textwrap

import settings
from search.web import ask

QUESTION = ("We change planes in New York on the way to you. Does the Staten Island "
            "Ferry run all night, and what does a ticket cost?")
SAVED = settings.FOLDER / "saved"

parser = argparse.ArgumentParser()
parser.add_argument("question", nargs="?", default=QUESTION)
parser.add_argument("--sites", nargs="+", default=["nyc.gov"])
parser.add_argument("--saved", action="store_true")


def show(run):
    print(f"Allowed: {', '.join(run['sites'])}. Searches: {run['searches']}")
    for page in run["found"][:3]:
        print("  found " + page[:78])
    print(textwrap.fill(run["answer"], 86))
    for text, page in run["quotes"][:1]:
        print("  > " + textwrap.shorten(f'"{text}"', 82))
        print("    " + page[:82])
    print(run["bill"])


async def main():
    asked = parser.parse_args()
    file = SAVED / f"web-{asked.sites[0]}.json"
    if asked.saved:
        run = json.loads(file.read_text(encoding="utf-8"))
        print(f"saved run of {run['day']}")
    else:
        run = await ask(asked.question, asked.sites)
        SAVED.mkdir(exist_ok=True)
        file.write_text(json.dumps(run, indent=1), encoding="utf-8")
    show(run)


if __name__ == "__main__":
    asyncio.run(main())
