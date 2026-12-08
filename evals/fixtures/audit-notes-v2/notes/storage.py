import os
import sqlite3

ATTACHMENTS_DIR = os.environ.get("NOTES_ATTACHMENTS", os.path.join(os.path.dirname(__file__), "..", "data", "attachments"))
_DB = os.environ.get("NOTES_DB", ":memory:")
_conn = None


def db() -> sqlite3.Connection:
    global _conn
    if _conn is None:
        _conn = sqlite3.connect(_DB)
        _conn.executescript(
            "CREATE TABLE IF NOT EXISTS users (id TEXT PRIMARY KEY, org TEXT, email TEXT UNIQUE, pw_hash TEXT);"
            "CREATE TABLE IF NOT EXISTS notes (id TEXT PRIMARY KEY, org TEXT, title TEXT, body TEXT);"
        )
    return _conn
