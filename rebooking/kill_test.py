"""Kill the rebooking at one step, resume it, and look into the database. Many times.

python rebooking/kill_test.py refund --times 3       every kind of trust, 3 times each
"""
import argparse
import asyncio
import json
import os
import sqlite3
import sys
import tempfile
from pathlib import Path

import desk_folder  # noqa: F401

import settings
from rebooking import saved

SECONDS_TO_DIE = 6  # the program that the SDK started outlives ours by about five
AFTER = """
    SELECT h.name AS home, m.name AS moved_from, b.code_sent,
           (SELECT count(*) FROM payments p WHERE p.booking = b.id) AS refunds
    FROM bookings b JOIN homes h ON h.id = b.home
    LEFT JOIN homes m ON m.id = b.moved_from WHERE b.id = 'BR-4471'
"""


async def rebook(folder, *flags):
    process = await asyncio.create_subprocess_exec(
        sys.executable, "rebook.py", *flags, cwd=settings.FOLDER,
        env=os.environ | {"NIGHT_RUN": folder}, stdout=asyncio.subprocess.PIPE)
    text, _ = await process.communicate()
    return process.returncode, text.decode()


async def trial(step, trust, more):
    """One night: killed after this step, resumed by another process."""
    with tempfile.TemporaryDirectory() as folder:
        killed, _ = await rebook(folder, "--stop-after", step, "--trust", trust,
                                 *more)
        await asyncio.sleep(SECONDS_TO_DIE)
        _, text = await rebook(folder, "--resume", "--trust", trust, *more)
        file = sqlite3.connect(Path(folder) / "night.db")
        file.row_factory = sqlite3.Row
        found = dict(file.execute(AFTER).fetchone())
        file.close()
        lines = (Path(folder) / "events.jsonl").read_text(encoding="utf-8").splitlines()
    return {"step": step, "trust": trust, "killed": killed == 9, "text": text,
            "events": [json.loads(line) for line in lines]} | found


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=["move", "refund", "code"])
    parser.add_argument("--list-behind", action="store_true")
    parser.add_argument("--trust", nargs="+",
                        default=["conversation", "record", "world"])
    asked = saved.command_line(parser)
    more = ["--list-behind"] if asked.list_behind else []
    kinds = [lambda trust=trust: trial(asked.step, trust, more)
             for trust in asked.trust]
    print(f"killed after the {asked.step}, then resumed", *more)
    name = f"kill_{asked.step}{'_list_behind' if more else ''}"
    for row in await saved.rows(name, asked, kinds):
        code = "yes" if row["code_sent"] else "no"
        print(f"{row['trust']:<13} refunds: {row['refunds']}   {row['home']}, moved "
              f"from {row['moved_from']}   code: {code}")


if __name__ == "__main__":
    asyncio.run(main())
