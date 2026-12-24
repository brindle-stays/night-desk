"""Make all made-up data of this module, about 15 seconds: python prepare.py

The month of numbers, the boards, the ten thousand cases and the night of the hunt.
Prometheus must not run meanwhile. The same data comes out every time.
"""
import subprocess
import sys

import settings

STEPS = ("alarms/make_boards.py", "alarms/make_month.py", "traces/make_night.py",
         "traces/keep.py", "hunt/make_hunt.py")


def main():
    for step in STEPS:
        subprocess.run([sys.executable, step], cwd=settings.FOLDER, check=True)


if __name__ == "__main__":
    main()
