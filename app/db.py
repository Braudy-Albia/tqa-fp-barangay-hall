"""Database helpers. SQLite keeps everything in one file: app/barangay.db."""
import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("BRGY_DB_PATH", os.path.join(BASE_DIR, "barangay.db"))

SCHEMA = """
DROP TABLE IF EXISTS requests;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    full_name TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('resident', 'secretary'))
);

CREATE TABLE requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    reference_no TEXT NOT NULL UNIQUE,
    user_id INTEGER NOT NULL REFERENCES users(id),
    document_type TEXT NOT NULL,
    full_name TEXT NOT NULL,
    purok TEXT NOT NULL,
    purpose TEXT NOT NULL,
    contact_number TEXT NOT NULL,
    fee INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'Pending',
    submitted_on TEXT NOT NULL,
    release_date TEXT,
    claimant_name TEXT
);
"""


def load_env(path=None):
    """Read KEY=value lines from app/.env into os.environ (no extra package needed)."""
    path = path or os.path.join(BASE_DIR, ".env")
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as env_file:
        for line in env_file:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip())


def connect(path=None):
    conn = sqlite3.connect(path or DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_schema(conn):
    conn.executescript(SCHEMA)
    conn.commit()
