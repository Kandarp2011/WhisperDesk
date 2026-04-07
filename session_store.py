"""
SessionStore - saves transcription history to SQLite.
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "sessions.db")


class SessionStore:
    def __init__(self):
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(DB_PATH)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                raw_text TEXT,
                cleaned_text TEXT,
                summary TEXT,
                duration_sec REAL
            )
        """)
        conn.commit()
        conn.close()

    def save(self, raw_text, cleaned_text, summary=None, duration_sec=0.0):
        conn = sqlite3.connect(DB_PATH)
        conn.execute(
            "INSERT INTO sessions (timestamp, raw_text, cleaned_text, summary, duration_sec) VALUES (?,?,?,?,?)",
            (datetime.now().isoformat(), raw_text, cleaned_text, summary, duration_sec)
        )
        conn.commit()
        conn.close()

    def get_recent(self, limit=20):
        conn = sqlite3.connect(DB_PATH)
        rows = conn.execute(
            "SELECT timestamp, cleaned_text, summary FROM sessions ORDER BY id DESC LIMIT ?",
            (limit,)
        ).fetchall()
        conn.close()
        return rows

    def get_all_text(self):
        """Return all cleaned transcriptions as one block."""
        conn = sqlite3.connect(DB_PATH)
        rows = conn.execute(
            "SELECT cleaned_text FROM sessions ORDER BY id"
        ).fetchall()
        conn.close()
        return "\n\n".join(r[0] for r in rows if r[0])
