"""Database operations."""
import sqlite3
import datetime
from typing import Optional

from .schema import get_schema_statements

def get_connection(db_path: str) -> sqlite3.Connection:
    """Return a database connection with row factory set."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def init_db(db_path: str) -> None:
    """Initialize the database with the schema."""
    conn = get_connection(db_path)
    try:
        cursor = conn.cursor()
        for statement in get_schema_statements():
            cursor.execute(statement)
        conn.commit()
    finally:
        conn.close()

def insert_snapshot(
    conn: sqlite3.Connection, 
    competitor_name: str, 
    content: str, 
    data_source_used: str, 
    screenshot_path: Optional[str] = None
) -> int:
    """Insert a new snapshot for a competitor."""
    cursor = conn.cursor()
    now = datetime.datetime.utcnow().isoformat()
    cursor.execute(
        """INSERT INTO snapshots 
           (competitor_name, content, data_source_used, screenshot_path, created_at) 
           VALUES (?, ?, ?, ?, ?)""",
        (competitor_name, content, data_source_used, screenshot_path, now)
    )
    conn.commit()
    return cursor.lastrowid

def get_latest_snapshot(conn: sqlite3.Connection, competitor_name: str) -> Optional[dict]:
    """Get the most recent snapshot for a competitor."""
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM snapshots WHERE competitor_name = ? ORDER BY created_at DESC LIMIT 1",
        (competitor_name,)
    )
    row = cursor.fetchone()
    return dict(row) if row else None

def get_snapshot_history(conn: sqlite3.Connection, competitor_name: str, limit: int = 5) -> list[dict]:
    """Get recent snapshots for a competitor."""
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM snapshots WHERE competitor_name = ? ORDER BY created_at DESC LIMIT ?",
        (competitor_name, limit)
    )
    return [dict(row) for row in cursor.fetchall()]

def insert_flag(conn: sqlite3.Connection, competitor_name: str, reason: str, confidence: float) -> int:
    """Insert a significance flag."""
    cursor = conn.cursor()
    now = datetime.datetime.utcnow().isoformat()
    cursor.execute(
        "INSERT INTO flags (competitor_name, reason, confidence, created_at) VALUES (?, ?, ?, ?)",
        (competitor_name, reason, confidence, now)
    )
    conn.commit()
    return cursor.lastrowid

def get_recent_flags(conn: sqlite3.Connection, competitor_name: str, limit: int = 10) -> list[dict]:
    """Get recent flags for a competitor."""
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM flags WHERE competitor_name = ? ORDER BY created_at DESC LIMIT ?",
        (competitor_name, limit)
    )
    return [dict(row) for row in cursor.fetchall()]

def get_all_competitor_names(conn: sqlite3.Connection) -> list[str]:
    """Get all distinct competitor names seen in snapshots."""
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT competitor_name FROM snapshots")
    return [row["competitor_name"] for row in cursor.fetchall()]

def get_layer_usage_summary(conn: sqlite3.Connection) -> dict:
    """Return a summary of how many times each data source was used."""
    cursor = conn.cursor()
    cursor.execute(
        "SELECT data_source_used, COUNT(*) as count FROM snapshots GROUP BY data_source_used"
    )
    return {row["data_source_used"]: row["count"] for row in cursor.fetchall()}

if __name__ == "__main__":
    import os
    test_db = "test.db"
    init_db(test_db)
    conn = get_connection(test_db)
    
    insert_snapshot(conn, "TestCorp", "Test content", "tavily_extract", None)
    insert_flag(conn, "TestCorp", "Price changed", 0.95)
    
    snap = get_latest_snapshot(conn, "TestCorp")
    print("Latest snapshot:", snap)
    
    summary = get_layer_usage_summary(conn)
    print("Usage summary:", summary)
    
    conn.close()
    os.remove(test_db)
