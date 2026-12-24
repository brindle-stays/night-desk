"""A small storm: the same result twice, and nothing that is written into it."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
STORM = ROOT / "storm"


def test_the_storm_is_the_one_in_the_file():
    lines = (STORM / "friday.jsonl").read_text(encoding="utf-8").splitlines()
    storm = [json.loads(line) for line in lines]
    minutes = [one["at"] // 60 for one in storm]
    machines = [one for one in storm if one["sender"] == "machine"]
    assert len(storm) == 3_000 and len({one["booking"] for one in storm}) == 800
    assert max(minutes.count(minute) for minute in range(60)) == 240
    assert len(machines) == 900 and machines[0]["owner"] == "Longshore Homes"


def test_two_replays_are_equal():
    """Two at the same time, each with 300 messages."""
    runs = [subprocess.Popen(
        [sys.executable, str(STORM / "replay.py"), "--first", "300", "--dry"],
        stdout=subprocess.PIPE, text=True, encoding="utf-8") for _ in range(2)]
    first, second = (run.communicate()[0].split("result ")[1] for run in runs)
    assert first == second
