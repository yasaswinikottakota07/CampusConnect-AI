
import sqlite3
from pathlib import Path
from datetime import datetime, timezone
from contextlib import closing

DB_PATH = Path(__file__).parent / "instance" / "campus.db"


def init_db():
    DB_PATH.parent.mkdir(exist_ok=True)

    with closing(sqlite3.connect(DB_PATH)) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS visitor_entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                purpose TEXT NOT NULL,
                department TEXT NOT NULL,
                registered_at TEXT NOT NULL,
                status TEXT DEFAULT 'PENDING',
                entry_time TEXT,
                exit_time TEXT
            )
        """)
        conn.commit()


def register_visitor(name, purpose, department):
    init_db()

    registered_at = datetime.now(timezone.utc).isoformat()

    with closing(sqlite3.connect(DB_PATH)) as conn:
        cursor = conn.execute("""
            INSERT INTO visitor_entries
            (name, purpose, department, registered_at)
            VALUES (?, ?, ?, ?)
        """, (name, purpose, department, registered_at))

        conn.commit()
        return cursor.lastrowid


def get_visitors():
    init_db()

    with closing(sqlite3.connect(DB_PATH)) as conn:
        conn.row_factory = sqlite3.Row

        return [
            dict(row) for row in conn.execute(
                "SELECT * FROM visitor_entries ORDER BY id DESC"
            )
        ]


if __name__ == "__main__":
    init_db()
    print("Visitor database created successfully!")
