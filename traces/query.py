"""Ask the night a question: python traces/query.py by_owner [hunt/night.db]

The questions stand in traces/queries, one file each. Without a name: the list.
"""
import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).parent


def text(value):
    """A weighted count is a decimal number: 9474.0 is written 9474."""
    whole = isinstance(value, float) and value.is_integer()
    return str(int(value) if whole else value)


def show(found, limit=12):
    names = [column[0] for column in found.description]
    rows = [[text(value) for value in row] for row in found.fetchmany(limit)]
    widths = [max(map(len, column)) for column in zip(names, *rows)]
    for row in [names, *rows]:
        first = row[0].ljust(widths[0])
        print("  ".join([first, *(value.rjust(width)
                                  for value, width in zip(row[1:], widths[1:]))]))


def main():
    if len(sys.argv) < 2:
        return print(*sorted(file.stem for file in (HERE / "queries").glob("*.sql")))
    question = (HERE / "queries" / f"{sys.argv[1]}.sql").read_text(encoding="utf-8")
    data = sqlite3.connect(sys.argv[2] if len(sys.argv) > 2 else HERE / "night.db")
    show(data.execute(question))


if __name__ == "__main__":
    main()
