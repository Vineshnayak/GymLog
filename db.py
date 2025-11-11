# db.py — SQLite helpers
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "gym.db"

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db():
    schema_sql = (Path(__file__).parent / "schema.sql").read_text(encoding="utf-8")
    sample_sql = (Path(__file__).parent / "sample_data.sql").read_text(encoding="utf-8")
    with get_conn() as conn:
        conn.executescript(schema_sql)
        conn.executescript(sample_sql)

def ensure_db():
    # Create DB if not exists (or empty)
    if not DB_PATH.exists() or DB_PATH.stat().st_size == 0:
        init_db()
