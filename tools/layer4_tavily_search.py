"""Layer 4: Tavily Search Only."""
from typing import Optional, List, Dict
from rich.console import Console

from .layer1_tavily_extract import get_tavily_client
from .rate_limit import retry_with_backoff, tavily_counter
from .content_check import is_content_usable

console = Console()

def build_search_query(competitor_name: str) -> str:
    """Construct a targeted query for a competitor."""
    return f"{competitor_name} (pricing OR features OR new launch OR product update)"

def format_search_results(results: List[Dict]) -> str:
    """Format raw search results into a clean string."""
    formatted = []
    for r in results:
        title = r.get("title", "No Title")
        url = r.get("url", "No URL")
        content = r.get("content", "")
        formatted.append(f"- {title} ({url})\n  {content}")
    return "\n\n".join(formatted)

@retry_with_backoff(max_retries=3, base_delay=2.0)
def _do_tavily_search(query: str, days: int, max_results: int) -> dict:
    client = get_tavily_client()
    tavily_counter.increment("search")
    return client.search(query=query, search_depth="basic", max_results=max_results)

def try_tavily_search(competitor_name: str, days: int = 7, max_results: int = 5) -> Optional[str]:
    """Attempt to gather data via search alone."""
    query = build_search_query(competitor_name)
    try:
        response = _do_tavily_search(query, days, max_results)
        results = response.get("results", [])
        if not results:
            return None
            
        formatted_text = format_search_results(results)
        if not is_content_usable(formatted_text):
            return None
            
        return formatted_text
    except Exception:
        return None
