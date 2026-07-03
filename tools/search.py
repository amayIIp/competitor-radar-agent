"""Search tools."""
import os
from typing import List, Dict
from tavily import TavilyClient
from rich.console import Console

from .rate_limit import retry_with_backoff, tavily_counter

console = Console()

def get_tavily_client() -> TavilyClient:
    """Initialize and return a Tavily client."""
    api_key = os.environ.get("TAVILY_API_KEY")
    if not api_key:
        raise ValueError("TAVILY_API_KEY environment variable is missing. Check your .env file.")
    return TavilyClient(api_key=api_key)

def build_search_query(competitor_name: str) -> str:
    """Construct a targeted query for a competitor."""
    return f"{competitor_name} (pricing OR features OR new launch OR product update)"

@retry_with_backoff(max_retries=3, base_delay=2.0)
def search_web(query: str, days: int = 7, max_results: int = 5) -> List[Dict]:
    """Search the web using Tavily."""
    try:
        client = get_tavily_client()
        tavily_counter.increment()
        response = client.search(query=query, search_depth="basic", max_results=max_results)
        return response.get("results", [])
    except Exception as e:
        console.print(f"[bold red]Web search completely failed: {e}[/bold red]")
        return []

def format_search_results(results: List[Dict]) -> str:
    """Format raw search results into a clean string."""
    if not results:
        return "No recent news found."
    
    formatted = []
    for r in results:
        formatted.append(f"- {r.get('title', 'No Title')} ({r.get('url', 'No URL')})\n  {r.get('content', '')}")
    return "\n\n".join(formatted)
