"""Start the alarms of the desk: python alarms/start.py

Prometheus holds the numbers and the rules, Grafana draws the boards. Both run as
plain programs from the folder `programs`, and nobody has to sign in.
"""
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))

import programs  # noqa: E402

NUMBERS = "http://localhost:9090"
BOARDS = "http://localhost:3000"
FOR_GRAFANA = {
    "GF_PATHS_PROVISIONING": str(HERE / "grafana" / "provisioning"),
    "GF_PATHS_DATA": str(programs.LOGS / "grafana"),
    "GF_PATHS_LOGS": str(programs.LOGS / "grafana"),
    "BOARDS": str(HERE / "grafana" / "boards"),
    "GF_SERVER_HTTP_ADDR": "127.0.0.1",
    "GF_AUTH_ANONYMOUS_ENABLED": "true",      # only for a computer of your own
    "GF_AUTH_DISABLE_LOGIN_FORM": "true",
    "GF_USERS_DEFAULT_THEME": "dark",
    "GF_ANALYTICS_REPORTING_ENABLED": "false",
    "GF_ANALYTICS_CHECK_FOR_UPDATES": "false",
    "GF_ANALYTICS_CHECK_FOR_PLUGIN_UPDATES": "false",
    "GF_PLUGINS_PREINSTALL_DISABLED": "true",
}


def run(name, *options, **more):
    program = programs.find(name)
    log = open(programs.LOGS / f"{name}.log", "w", encoding="utf-8")
    return subprocess.Popen([program, *options], stdout=log, stderr=log, **more)


def main():
    if not (HERE / "data").exists():
        raise SystemExit("First make the numbers: python prepare.py")
    running = [run("prometheus", f"--config.file={HERE / 'prometheus.yml'}",
                   f"--storage.tsdb.path={HERE / 'data'}",
                   "--storage.tsdb.retention.time=10y",
                   "--web.enable-lifecycle",  # ring.py may say: read the rules again
                   "--web.listen-address=127.0.0.1:9090")]
    home = programs.find("grafana").parent.parent
    running.append(run("grafana", "server", "--homepath", str(home),
                       env=os.environ | FOR_GRAFANA))
    programs.wait_for(f"{NUMBERS}/-/ready")
    programs.wait_for(f"{BOARDS}/api/dashboards/uid/hunt")  # the last board is there
    print(f"numbers and rules  {NUMBERS}/alerts")
    for name in ("promise", "night", "money", "hunt"):
        print(f"{name:<17}  {BOARDS}/d/{name}?kiosk")
    print("Ctrl+C ends both.", flush=True)
    try:
        running[0].wait()
    except KeyboardInterrupt:
        for program in running:
            program.terminate()


if __name__ == "__main__":
    main()
