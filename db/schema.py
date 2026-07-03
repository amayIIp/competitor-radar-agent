"""Database schema definitions."""

def get_schema_statements() -> list[str]:
    """Return CREATE TABLE statements for the app."""
    return [
        """
        CREATE TABLE IF NOT EXISTS snapshots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            competitor_name TEXT NOT NULL,
            content TEXT NOT NULL,
            data_source_used TEXT NOT NULL,
            screenshot_path TEXT,
            created_at TEXT NOT NULL
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS flags (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            competitor_name TEXT NOT NULL,
            reason TEXT NOT NULL,
            confidence REAL,
            created_at TEXT NOT NULL
        )
        """
    ]
