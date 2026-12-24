"""One door to the data. The storm replay puts a copy behind it."""
import sqlite3

import settings

FILE = settings.FOLDER / "data" / "brindle.db"
_connection = None


def use(connection):
    """Work on this database from now on."""
    global _connection
    connection.row_factory = sqlite3.Row
    _connection = connection


def copy():
    """A copy in memory: whatever happens to it, the file stays as it is."""
    in_memory = sqlite3.connect(":memory:", isolation_level=None)
    original = sqlite3.connect(FILE)
    original.backup(in_memory)
    original.close()
    return in_memory


def rows(sql, *values):
    """Every row that fits, as plain dictionaries."""
    return [dict(row) for row in _open().execute(sql, values)]


def change(sql, *values):
    """Write, and say how many rows changed."""
    return _open().execute(sql, values).rowcount


def _open():
    if _connection is None:
        use(sqlite3.connect(FILE, isolation_level=None))
    return _connection
