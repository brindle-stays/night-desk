"""Make data/brindle.db: 2,400 homes and 6,000 bookings, all of them made up.

The seed is fixed, so everybody gets the same homes. Run it again to start fresh.
"""
import json
import random
import sqlite3

import database
import settings
from making.owners_and_homes import make_homes, make_owners
from making.stays import make_bookings, refunds_paid_twice

SEED = 2027

TABLES = """
DROP TABLE IF EXISTS owners;
DROP TABLE IF EXISTS homes;
DROP TABLE IF EXISTS bookings;
DROP TABLE IF EXISTS closures;
DROP TABLE IF EXISTS payments;
DROP TABLE IF EXISTS emails;
CREATE TABLE owners (id INTEGER PRIMARY KEY, name TEXT, email TEXT);
CREATE TABLE homes (id INTEGER PRIMARY KEY, name TEXT UNIQUE, owner INTEGER,
    town TEXT, road TEXT, east REAL, north REAL, sleeps INTEGER, steps INTEGER,
    says TEXT, door_code TEXT, manual TEXT);
CREATE TABLE bookings (id TEXT PRIMARY KEY, home INTEGER, guest TEXT, party INTEGER,
    first_night TEXT, last_night TEXT, note TEXT, moved_from INTEGER,
    code_sent INTEGER DEFAULT 0);
CREATE TABLE closures (road TEXT, night TEXT, text TEXT);
CREATE TABLE payments (booking TEXT, dollars INTEGER, reason TEXT, night TEXT,
    key TEXT UNIQUE);
CREATE TABLE emails (night TEXT, receiver TEXT, subject TEXT, text TEXT);
CREATE INDEX by_home ON bookings (home, first_night, last_night);
"""


def read(name):
    file = settings.FOLDER / "making" / name
    return json.loads(file.read_text(encoding="utf-8"))


def main():
    words, fixed, dice = read("words.json"), read("fixtures.json"), random.Random(SEED)
    owners = make_owners(words, fixed, dice)
    homes = make_homes(words, fixed, dice)
    bookings = make_bookings(homes, words, fixed, dice)

    database.FILE.parent.mkdir(exist_ok=True)
    file = sqlite3.connect(database.FILE)
    file.executescript(TABLES)
    file.executemany("INSERT INTO owners VALUES (:id, :name, :email)", owners)
    file.executemany(
        "INSERT INTO homes VALUES (:id, :name, :owner, :town, :road, :east, :north,"
        " :sleeps, :steps, :says, :door_code, :manual)", homes)
    file.executemany(
        "INSERT INTO bookings VALUES (:id, :home, :guest, :party, :first_night,"
        " :last_night, :note, NULL, 0)", bookings)
    file.execute("INSERT INTO closures VALUES (:road, :night, :text)", fixed["closure"])
    file.executemany("INSERT INTO payments VALUES (?, ?, ?, ?, NULL)",
                     refunds_paid_twice(bookings, dice))
    file.commit()
    file.execute("VACUUM")
    file.close()
    print(f"{database.FILE.name}: {len(owners)} owners, {len(homes):,} homes, "
          f"{len(bookings):,} bookings")


if __name__ == "__main__":
    main()
