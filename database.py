"""
database.py

Contains EventDatabase class for SQLite storage of events.
"""
import sqlite3
from typing import Optional


class EventDatabase:
    """Simple wrapper around SQLite for storing events.

    Table `events` schema:
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      timestamp TEXT,
      event_type TEXT,
      value INTEGER
    """

    def __init__(self, db_path: str = "events.db"):
        self.db_path = db_path
        self.conn: Optional[sqlite3.Connection] = None
        self._connect()
        self._create_table()

    def _connect(self) -> None:
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)

    def _create_table(self) -> None:
        cur = self.conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                event_type TEXT,
                value INTEGER
            )
            """
        )
        self.conn.commit()

    def insert_event(self, timestamp: str, event_type: str, value: int) -> None:
        cur = self.conn.cursor()
        cur.execute(
            "INSERT INTO events (timestamp, event_type, value) VALUES (?, ?, ?)",
            (timestamp, event_type, value),
        )
        self.conn.commit()

    def close(self) -> None:
        if self.conn:
            self.conn.close()
            self.conn = None


if __name__ == "__main__":
    # quick smoke test
    db = EventDatabase(':memory:')
    db.insert_event('2025-01-01T00:00:00Z', 'MOTION_DETECTED', 1234)
    cur = db.conn.cursor()
    cur.execute('SELECT * FROM events')
    print(cur.fetchall())
    db.close()
