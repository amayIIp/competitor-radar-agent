"""LangGraph state machine wiring."""
from langgraph.graph import StateGraph, END
from state import AgentState

from nodes.memory import load_memory_node, save_memory_node
from nodes.gather import gather_node
from nodes.analyze import analyze_node
from nodes.flag import flag_node, skip_node
from nodes.synthesize import synthesize_node

def route_after_analyze(state: AgentState) -> str:
    """Decide whether to flag or skip based on significance."""
    if state.get("is_significant"):
        return "flag"
    return "skip"

def build_graph() -> StateGraph:
    """Build and compile the LangGraph."""
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("load_memory", load_memory_node)
    workflow.add_node("gather", gather_node)
    workflow.add_node("analyze", analyze_node)
    workflow.add_node("flag", flag_node)
    workflow.add_node("skip", skip_node)
    workflow.add_node("save_memory", save_memory_node)
    workflow.add_node("synthesize", synthesize_node)
    
    # Edges
    workflow.set_entry_point("load_memory")
    workflow.add_edge("load_memory", "gather")
    workflow.add_edge("gather", "analyze")
    
    workflow.add_conditional_edges(
        "analyze",
        route_after_analyze,
        {
            "flag": "flag",
            "skip": "skip"
        }
    )
    
    workflow.add_edge("flag", "save_memory")
    workflow.add_edge("skip", "save_memory")
    workflow.add_edge("save_memory", "synthesize")
    workflow.add_edge("synthesize", END)
    
    return workflow.compile()
