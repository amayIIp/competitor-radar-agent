"""Gathering node (cascade fallback)."""
from state import AgentState
from tools.fallback_chain import gather_competitor_data

def resolve_competitor_url(state: AgentState) -> str:
    """Get the URL for the current competitor from the state."""
    for comp in state["competitors"]:
        if comp["name"] == state["current_competitor"]:
            return comp["url"]
    raise ValueError(f"Competitor {state['current_competitor']} not found in list.")

def gather_node(state: AgentState) -> dict:
    """Gather current intel using the cascading fallback chain."""
    competitor = state["current_competitor"]
    url = resolve_competitor_url(state)
    attempts = state.get("gather_attempts", 0) + 1
    
    # We retrieve the screenshot_dir indirectly or from a known config
    # For simplicity, hardcoded relative path matching config.py
    screenshot_dir = "data/screenshots"
    
    result = gather_competitor_data(competitor, url, screenshot_dir)
    
    return {
        "current_findings": result["content"],
        "data_source_used": result["data_source_used"],
        "screenshot_path": result["screenshot_path"],
        "gather_success": True,  # Always completes now
        "gather_attempts": attempts
    }
