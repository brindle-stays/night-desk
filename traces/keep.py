"""We can't keep every trace. Which ones do we keep? python traces/keep.py

At the start: one in ten, before anybody knows how the case ends.
At the end:   every failed case, and one in ten of the others.
"""
import sqlite3
from pathlib import Path

FILE = Path(__file__).parent / "night.db"
SHARE = 0.10


def lucky(trace, share=SHARE):
    """One in ten, like dice, and every program throws the same."""
    return int(trace[-16:], 16) < share * 2 ** 64


def at_the_start(case):
    """Weight of a kept case, or None. Nobody knows yet how it ends."""
    return 1 / SHARE if lucky(case["trace"]) else None


def at_the_end(case):
    """A failed case stands for itself, a lucky good one for ten."""
    if not case["ok"]:
        return 1
    return 1 / SHARE if lucky(case["trace"]) else None


def keep(data, table, rule):
    data.execute(f"DROP TABLE IF EXISTS {table}")
    data.execute(f"CREATE TABLE {table} AS SELECT *, 1.0 AS weight FROM cases LIMIT 0")
    kept = [(*case, weight) for case in data.execute("SELECT * FROM cases")
            if (weight := rule(case))]
    marks = ", ".join("?" * len(kept[0]))
    data.executemany(f"INSERT INTO {table} VALUES ({marks})", kept)
    failed = sum(not case[-3] for case in kept)
    print(f"{table:<14} {len(kept):>6,} cases kept, {failed:>4} of them failed")


def main():
    data = sqlite3.connect(FILE)
    data.row_factory = sqlite3.Row
    total, failed = data.execute("SELECT count(*), sum(NOT ok) FROM cases").fetchone()
    print(f"{'the night':<14} {total:>6,} cases,      {failed:>4} of them failed")
    keep(data, "kept_at_start", at_the_start)
    keep(data, "kept_at_end", at_the_end)
    data.commit()


if __name__ == "__main__":
    main()
