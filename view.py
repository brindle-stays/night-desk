"""Start the viewer for traces: python view.py

Jaeger is one program without an installer. Unpack it into the folder `programs`.
"""
import os
import subprocess

import programs

PAGE = "http://localhost:16686"


def main():
    jaeger = programs.find("jaeger")
    log = open(programs.LOGS / "jaeger.log", "w", encoding="utf-8")
    viewer = subprocess.Popen([jaeger], stdout=log, stderr=log,
                              env=os.environ | {"OTEL_SDK_DISABLED": "true"})
    programs.wait_for(PAGE)
    print(f"viewer: {PAGE}  (Ctrl+C ends it, and it forgets all traces)", flush=True)
    try:
        viewer.wait()
    except KeyboardInterrupt:
        viewer.terminate()


if __name__ == "__main__":
    main()
