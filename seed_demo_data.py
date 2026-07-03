"""Seed data for the database."""
import os
from datetime import datetime, timedelta
from db.database import init_db, get_connection
from config import DB_PATH

def seed_data():
    """Insert fake previous snapshots."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    init_db(DB_PATH)
    conn = get_connection(DB_PATH)
    cursor = conn.cursor()
    
    # Insert 1 week old snapshot
    past_date = (datetime.utcnow() - timedelta(days=7)).isoformat()
    
    snaps = [
        ("Sabre", "Core products include airline passenger solutions and hospitality tools. No recent pricing updates.", past_date),
        ("CompetitorB", "Standard features only. Focusing on traditional markets.", past_date)
    ]
    
    for comp, content, date in snaps:
        cursor.execute(
            """INSERT INTO snapshots 
               (competitor_name, content, data_source_used, screenshot_path, created_at) 
               VALUES (?, ?, ?, ?, ?)""",
            (comp, content, "tavily_extract", None, date)
        )
    
    conn.commit()
    conn.close()
    print(f"Inserted {len(snaps)} seed snapshots into {DB_PATH}.")

if __name__ == "__main__":
    seed_data()
