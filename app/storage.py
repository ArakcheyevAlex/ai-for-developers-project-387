import os
import sqlite3
from collections.abc import Iterator
from contextlib import closing, contextmanager


@contextmanager
def database() -> Iterator[sqlite3.Connection]:
    path = os.environ.get("CALENDAR_DB", "calendar.db")
    with closing(sqlite3.connect(path, timeout=2)) as connection:
        connection.row_factory = sqlite3.Row
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS meeting_types (
                sequence INTEGER PRIMARY KEY,
                id TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                description TEXT NOT NULL,
                duration_minutes INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS bookings (
                meeting_type_id TEXT NOT NULL REFERENCES meeting_types(id),
                start TEXT PRIMARY KEY NOT NULL,
                end TEXT NOT NULL,
                guest_name TEXT NOT NULL,
                guest_email TEXT NOT NULL
            );
            PRAGMA foreign_keys = ON;
        """)
        yield connection
