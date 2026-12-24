"""Give counters with their times to Prometheus, as finished blocks of data."""
import subprocess
from pathlib import Path

import programs

HERE = Path(__file__).parent
DATA = HERE / "data"


def write(file, rows):
    """The text form that Prometheus reads: series by series, oldest first.

    rows: (seconds, {(counter, label, value): count}), one for each minute
    """
    keys = sorted(rows[0][1])
    for name in sorted({key[0] for key in keys}):
        file.write(f"# TYPE {name.removesuffix('_total')} counter\n")
        for key in keys:
            if key[0] == name:
                series = f'{name}{{{key[1]}="{key[2]}"}}'
                file.writelines(f"{series} {count[key]:.6g} {at}\n"
                                for at, count in rows)
    file.write("# EOF\n")


def load(rows):
    """Prometheus must not run meanwhile: it looks for new data at its start."""
    lines = HERE / "lines.txt"
    with open(lines, "w", encoding="utf-8", newline="\n") as file:
        write(file, rows)
    subprocess.run([programs.find("promtool"), "tsdb", "create-blocks-from",
                    "openmetrics", lines, DATA], check=True, stdout=subprocess.DEVNULL)
    lines.unlink()
