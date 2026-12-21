import sqlite3
from pathlib import Path
from datetime import datetime, timezone

DB_NAME = Path(__file__).with_name("db.sqlite3")


def init_db():

    with sqlite3.connect(DB_NAME) as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                person_id TEXT,
                department TEXT,
                purpose TEXT,
                entry_time TEXT NOT NULL,
                exit_time TEXT
            )
        """)


def record_entry(
    name, category, person_id="",
    department="", purpose=""
):

    entry_time = datetime.now(timezone.utc).isoformat()

    with sqlite3.connect(DB_NAME) as conn:

        cursor = conn.execute("""
            INSERT INTO records
            (name, category, person_id, department,
             purpose, entry_time)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            name, category, person_id,
            department, purpose, entry_time
        ))

        return cursor.lastrowid


def get_records():

    with sqlite3.connect(DB_NAME) as conn:

        conn.row_factory = sqlite3.Row

        return conn.execute("""
            SELECT * FROM records
            ORDER BY id DESC
        """).fetchall()


def record_exit(record_id):

    exit_time = datetime.now(timezone.utc).isoformat()

    with sqlite3.connect(DB_NAME) as conn:

        cursor = conn.execute("""
            UPDATE records
            SET exit_time = ?
            WHERE id = ?
            AND exit_time IS NULL
        """, (exit_time, record_id))

        return cursor.rowcount == 1
