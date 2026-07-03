"""Flag and skip nodes."""
from rich.console import Console
from state import AgentState
from db.database import get_connection, insert_flag

console = Console()

def flag_node(state: AgentState) -> dict:
    """Record a significant change."""
    competitor = state["current_competitor"]
    reason = state.get("significance_reason", "")
    confidence = state.get("significance_confidence", 0.0)
    
    flag_entry = {
        "competitor": competitor,
        "reason": reason,
        "confidence": confidence
    }
    
    # Persist to DB
    conn = get_connection(state["db_path"])
    try:
        insert_flag(conn, competitor, reason, confidence)
    finally:
        conn.close()
        
    current_flags = state.get("flagged_changes", [])
    return {"flagged_changes": current_flags + [flag_entry]}

def skip_node(state: AgentState) -> dict:
    """Handle insignificant changes."""
    console.print(f"[bold cyan][AGENT DECISION] No significant change for {state['current_competitor']}, skipping.[/bold cyan]")
    return {}
