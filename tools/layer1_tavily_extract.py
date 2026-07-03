"""Layer 1: Tavily Extract."""
import os
from typing import Optional
from tavily import TavilyClient

from .rate_limit import retry_with_backoff, tavily_counter
from .content_check import is_content_usable

def get_tavily_client() -> TavilyClient:
    """Initialize and return a Tavily client."""
    api_key = os.environ.get("TAVILY_API_KEY")
    if not api_key:
        raise ValueError("TAVILY_API_KEY environment variable is missing. Check your .env file.")
    return TavilyClient(api_key=api_key)

@retry_with_backoff(max_retries=3, base_delay=2.0)
def _do_tavily_extract(url: str) -> dict:
    """Perform the actual extract call."""
    client = get_tavily_client()
    tavily_counter.increment("extract")
    return client.extract(urls=[url])

def try_tavily_extract(url: str) -> Optional[str]:
    """Attempt to extract full page content via Tavily."""
    try:
        response = _do_tavily_extract(url)
        results = response.get("results", [])
        if not results:
            return None
            
        content = results[0].get("raw_content", "")
        if not is_content_usable(content):
            return None
            
        return content
    except Exception:
        return None
