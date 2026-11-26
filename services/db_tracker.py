import sqlite3
from datetime import datetime

DB_PATH = "content_tracker.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS contents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            format TEXT DEFAULT 'Shorts',
            status TEXT DEFAULT 'Ide',
            hook_or_notes TEXT,
            views INTEGER DEFAULT 0,
            created_at TEXT
        )
    """)
    conn.commit()
    conn.close()

def add_content(title: str, fmt: str, status: str, notes: str = ""):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "INSERT INTO contents (title, format, status, hook_or_notes, created_at) VALUES (?, ?, ?, ?, ?)",
        (title, fmt, status, notes, datetime.now().strftime("%Y-%m-%d %H:%M"))
    )
    conn.commit()
    conn.close()

def get_all_contents():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, title, format, status, hook_or_notes, views, created_at FROM contents ORDER BY id DESC")
    rows = c.fetchall()
    conn.close()
    return rows

def update_content_metrics(content_id: int, status: str, views: int):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE contents SET status = ?, views = ? WHERE id = ?", (status, views, content_id))
    conn.commit()
    conn.close()
