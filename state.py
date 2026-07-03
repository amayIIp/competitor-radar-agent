"""State definitions for the LangGraph agent."""
from typing import TypedDict, List, Dict, Optional

class AgentState(TypedDict):
    """The state of the competitor intelligence agent."""
    competitors: List[Dict[str, str]]
    current_competitor: str
    last_snapshot: Optional[dict]
    current_findings: Optional[str]
    data_source_used: Optional[str]
    screenshot_path: Optional[str]
    gather_attempts: int
    gather_success: bool
    is_significant: Optional[bool]
    significance_reason: Optional[str]
    significance_confidence: Optional[float]
    flagged_changes: List[dict]
    final_report: Optional[str]
    db_path: str
