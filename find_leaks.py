"""Where do door codes and names stand in what we keep? python find_leaks.py

It knows the codes and the guests from the database and looks into every record.
"""
import re

import database
import settings

PLACES = {
    "the saved case": "cases/*.json",
    "the spans": "spans/*.jsonl",
    "the numbers": "records/numbers.jsonl",
    "the words": "records/words/*.json",
}


def secrets():
    """The door code and the two names for every booking."""
    return {row["id"]: (row["door_code"], row["guest"].replace(" ", "|"))
            for row in database.rows("SELECT b.id, b.guest, h.door_code FROM bookings b"
                                     " JOIN homes h ON h.id = b.home")}


def look(text, known):
    """Count codes and names of the bookings that this text is about."""
    found = {"door codes": 0, "names": 0}
    for booking in set(re.findall(r"BR-\d+", text)) & set(known):
        code, name = known[booking]
        found["door codes"] += len(re.findall(rf"(?<!\d){code}(?!\d)", text))
        found["names"] += len(re.findall(rf"\b(?:{name})\b", text))
    return found


def main():
    known = secrets()
    for place, pattern in PLACES.items():
        files = sorted(settings.FOLDER.glob(pattern))
        text = "\n".join(file.read_text(encoding="utf-8") for file in files)
        found = look(text, known)
        print(f"{place:<16} {len(files)} files, {len(text):>9,} characters:  "
              + ", ".join(f"{count:>3} {what}" for what, count in found.items()))


if __name__ == "__main__":
    main()
