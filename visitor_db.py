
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

def approve_visitor(visitor_id):
    return update_visitor(visitor_id, "PENDING", "APPROVED")


def reject_visitor(visitor_id):
    return update_visitor(visitor_id, "PENDING", "REJECTED")


def check_in_visitor(visitor_id):
    return update_visitor(visitor_id, "APPROVED", "INSIDE")


def check_out_visitor(visitor_id):
    return update_visitor(visitor_id, "INSIDE", "COMPLETED")


def update_visitor(visitor_id, old_status, new_status):
    init_db()
    now = datetime.now(timezone.utc).isoformat()

    with closing(sqlite3.connect(DB_PATH)) as conn:
        if new_status == "INSIDE":
            cursor = conn.execute("""
                UPDATE visitor_entries
                SET status = ?, entry_time = ?
                WHERE id = ? AND status = ?
            """, (new_status, now, visitor_id, old_status))

        elif new_status == "COMPLETED":
            cursor = conn.execute("""
                UPDATE visitor_entries
                SET status = ?, exit_time = ?
                WHERE id = ? AND status = ?
            """, (new_status, now, visitor_id, old_status))

        else:
            cursor = conn.execute("""
                UPDATE visitor_entries
                SET status = ?
                WHERE id = ? AND status = ?
            """, (new_status, visitor_id, old_status))

        conn.commit()
        return cursor.rowcount == 1
if __name__ == "__main__":
    init_db()
    print("Visitor database created successfully!")
