"""Memory nodes for DB interaction."""
from state import AgentState
from db.database import get_connection, get_latest_snapshot, insert_snapshot

def load_memory_node(state: AgentState) -> dict:
    """Load the latest snapshot for the current competitor."""
    conn = get_connection(state["db_path"])
    try:
        snapshot = get_latest_snapshot(conn, state["current_competitor"])
        return {"last_snapshot": snapshot}
    finally:
        conn.close()

def save_memory_node(state: AgentState) -> dict:
    """Save the current findings as a new snapshot."""
    conn = get_connection(state["db_path"])
    try:
        insert_snapshot(
            conn, 
            state["current_competitor"], 
            state["current_findings"],
            state["data_source_used"],
            state.get("screenshot_path")
        )
        return {}
    finally:
        conn.close()
