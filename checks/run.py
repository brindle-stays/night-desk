"""Run every check: python checks/run.py   No network, no key, no cost."""
import importlib
import inspect
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
sys.path.append(str(HERE.parent / "rebooking"))  # its commands stand there

import casebook  # noqa: E402  (the path has to be set first)
import database  # noqa: E402

casebook.saving = False


def main():
    count = 0
    for file in sorted(HERE.glob("test_*.py")):
        checks = importlib.import_module(file.stem)
        for name, check in inspect.getmembers(checks, inspect.isfunction):
            if name.startswith("test_") and check.__module__ == file.stem:
                database.use(database.copy())  # every check gets fresh data
                check()
                count += 1
        print(f"ok  {file.stem}")
    print(f"{count} checks passed")


if __name__ == "__main__":
    main()
