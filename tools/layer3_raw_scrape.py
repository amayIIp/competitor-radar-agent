"""Layer 3: Raw Scrape."""
import re
import requests
from bs4 import BeautifulSoup
from typing import Optional

from .content_check import is_content_usable

def build_headers() -> dict:
    """Return realistic request headers for scraping."""
    return {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    }

def fetch_html(url: str, timeout: int = 10) -> Optional[str]:
    """Fetch raw HTML from a URL."""
    try:
        response = requests.get(url, headers=build_headers(), timeout=timeout)
        response.raise_for_status()
        return response.text
    except Exception:
        return None

def extract_visible_text(html: str) -> str:
    """Extract visible text from HTML, stripping scripts/styles."""
    soup = BeautifulSoup(html, "html.parser")
    for element in soup(["script", "style", "nav", "footer", "noscript"]):
        element.decompose()
    text = soup.get_text(separator=" ", strip=True)
    return re.sub(r'\s+', ' ', text)

def truncate_text(text: str, max_chars: int = 5000) -> str:
    """Truncate text to a maximum length."""
    if len(text) <= max_chars:
        return text
    return text[:max_chars] + "... [TRUNCATED]"

def try_raw_scrape(url: str) -> Optional[str]:
    """Attempt raw scrape."""
    html = fetch_html(url)
    if not html:
        return None
        
    text = extract_visible_text(html)
    text = truncate_text(text)
    
    if not is_content_usable(text):
        return None
        
    return text
