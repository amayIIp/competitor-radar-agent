"""Fallback Chain Orchestrator."""
from rich.console import Console

from .layer1_tavily_extract import try_tavily_extract
from .layer2_screenshot_ocr import try_screenshot_ocr, OCR_AVAILABLE
from .layer3_raw_scrape import try_raw_scrape
from .layer4_tavily_search import try_tavily_search

console = Console()

def gather_competitor_data(competitor_name: str, url: str, screenshot_dir: str) -> dict:
    """Attempts gathering data through a 5-layer cascading fallback chain."""
    
    # Layer 1: Tavily Extract
    content = try_tavily_extract(url)
    if content:
        console.print("[bold green][FALLBACK] Succeeded at Layer 1 (tavily_extract)[/bold green]")
        return {
            "content": content,
            "data_source_used": "tavily_extract",
            "screenshot_path": None
        }
    console.print("[bold yellow][FALLBACK] Layer 1 (tavily_extract) failed or unusable, trying Layer 2...[/bold yellow]")
    
    # Layer 2: Screenshot OCR
    if not OCR_AVAILABLE:
        console.print("[bold yellow][FALLBACK] Layer 2 (screenshot_ocr) skipped (tesseract not found), trying Layer 3...[/bold yellow]")
    else:
        content, screenshot_path = try_screenshot_ocr(url, screenshot_dir, competitor_name)
        if content:
            console.print("[bold green][FALLBACK] Succeeded at Layer 2 (screenshot_ocr)[/bold green]")
            return {
                "content": content,
                "data_source_used": "screenshot_ocr",
                "screenshot_path": screenshot_path
            }
        console.print("[bold yellow][FALLBACK] Layer 2 (screenshot_ocr) failed or unusable, trying Layer 3...[/bold yellow]")
    
    # Layer 3: Raw Scrape
    content = try_raw_scrape(url)
    if content:
        console.print("[bold green][FALLBACK] Succeeded at Layer 3 (raw_scrape)[/bold green]")
        return {
            "content": content,
            "data_source_used": "raw_scrape",
            "screenshot_path": None
        }
    console.print("[bold yellow][FALLBACK] Layer 3 (raw_scrape) failed or unusable, trying Layer 4...[/bold yellow]")
    
    # Layer 4: Tavily Search Only
    content = try_tavily_search(competitor_name)
    if content:
        console.print("[bold green][FALLBACK] Succeeded at Layer 4 (search_only)[/bold green]")
        return {
            "content": content,
            "data_source_used": "search_only",
            "screenshot_path": None
        }
    console.print("[bold yellow][FALLBACK] Layer 4 (search_only) failed or unusable, trying Layer 5...[/bold yellow]")
    
    # Layer 5: None (Explicit insufficient data)
    console.print("[bold red][FALLBACK] Succeeded at Layer 5 (none) - all data gathering failed[/bold red]")
    return {
        "content": f"No usable data could be gathered for {competitor_name} this run (all fallback layers exhausted).",
        "data_source_used": "none",
        "screenshot_path": None
    }
