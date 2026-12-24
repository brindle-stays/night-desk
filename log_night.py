"""The storm hour writes a log, once in sentences and once in fields.

python log_night.py    the replay with a stand-in for Claude, about ten seconds
"""
import sys

import settings

sys.path.insert(0, str(settings.FOLDER / "storm"))

import project  # noqa: E402

import bookings  # noqa: E402
import desk  # noqa: E402
import fast_time  # noqa: E402
import programs  # noqa: E402
import tools  # noqa: E402
import two_logs  # noqa: E402
from storm import night, script  # noqa: E402

def with_message(handle):
    """Every step below knows for which message it works."""
    async def known(message):
        two_logs.message_now.set(message)
        return await handle(message)
    return known


def with_home(blanks):
    """The guest names the home, so a recorded reply knows it from the first step."""
    def filled(booking, results):
        return {"home": bookings.card(booking)["home"]} | blanks(booking, results)
    return filled


def main():
    settings.TODAY = "2027-02-12"
    programs.LOGS.mkdir(exist_ok=True)
    script.blanks = with_home(script.blanks)
    storm = project.messages()
    claude = night.set_the_scene(storm, "start")
    with (open(programs.LOGS / "sentences.log", "w", encoding="utf-8") as text_file,
          open(programs.LOGS / "fields.jsonl", "w", encoding="utf-8") as field_file):
        tools.run = two_logs.write_both(tools.run, text_file, field_file)
        desk.handle = with_message(desk.handle)
        fast_time.run(night.night(storm, claude))
    print(f"replay: {len(storm):,} messages, two logs in {programs.LOGS.name}/")


if __name__ == "__main__":
    main()
