"""Find the free programs of this module: unpacked into the folder `programs`."""
import os
import time
from urllib.error import URLError
from urllib.request import urlopen

import settings

FOLDER = settings.FOLDER / "programs"
LOGS = settings.FOLDER / "logs"
ENDING = ".exe" if os.name == "nt" else ""
PAGES = {
    "jaeger": "https://www.jaegertracing.io/download/",
    "prometheus": "https://prometheus.io/download/",
    "promtool": "https://prometheus.io/download/",
    "grafana": "https://grafana.com/grafana/download",
}


def find(name):
    """The program, however its folder is called."""
    LOGS.mkdir(exist_ok=True)
    for file in sorted(FOLDER.glob(f"**/{name}{ENDING}")):
        if file.is_file():
            return file
    raise SystemExit(f"{name} isn't in {FOLDER} yet. Get it from {PAGES[name]}")


def wait_for(page, seconds=60):
    """Until the page answers."""
    for _ in range(seconds * 5):
        try:
            return urlopen(page).status
        except (URLError, ConnectionError):
            time.sleep(0.2)
    raise SystemExit(f"{page} doesn't answer. Look into the folder {LOGS}.")
