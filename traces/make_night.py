"""Write ten thousand made-up cases into traces/night.db: python traces/make_night.py"""
import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))

from one_night import cases  # noqa: E402

FILE = HERE / "night.db"


def main():
    rows = list(cases())
    FILE.unlink(missing_ok=True)
    data = sqlite3.connect(FILE)
    names = list(rows[0])
    data.execute(f"CREATE TABLE cases ({', '.join(names)})")
    data.executemany(f"INSERT INTO cases VALUES ({', '.join('?' * len(names))})",
                     [tuple(row.values()) for row in rows])
    data.commit()
    data.close()
    failed = sum(not row["ok"] for row in rows)
    print(f"made up: {len(rows):,} cases of one night, {failed} failed "
          f"({failed / len(rows):.2%})")


if __name__ == "__main__":
    main()
