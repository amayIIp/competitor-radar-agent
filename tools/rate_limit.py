"""Rate limiting and retry tools."""
import time
import functools
from rich.console import Console

console = Console()

def retry_with_backoff(fn=None, max_retries: int = 3, base_delay: float = 2.0):
    """Decorator to retry a function with exponential backoff on 429/rate-limit errors."""
    if fn is None:
        return functools.partial(retry_with_backoff, max_retries=max_retries, base_delay=base_delay)
        
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        attempt = 0
        while attempt <= max_retries:
            try:
                return fn(*args, **kwargs)
            except Exception as e:
                error_msg = str(e).lower()
                is_rate_limit = "429" in error_msg or "rate limit" in error_msg
                
                if is_rate_limit and attempt < max_retries:
                    delay = base_delay * (2 ** attempt)
                    console.print(f"[bold yellow][RATE LIMIT] retrying in {delay}s... (Attempt {attempt + 1}/{max_retries})[/bold yellow]")
                    time.sleep(delay)
                    attempt += 1
                else:
                    raise
    return wrapper

class SimpleCallCounter:
    """Tracks how many calls have been made in the current run per endpoint."""
    def __init__(self, threshold: int = 15):
        self.counts = {"extract": 0, "search": 0}
        self.threshold = threshold
        
    def increment(self, endpoint: str):
        self.counts[endpoint] = self.counts.get(endpoint, 0) + 1
        total = sum(self.counts.values())
        if total > self.threshold:
            console.print(f"[bold red][WARNING] Tavily call count ({total}) has exceeded threshold ({self.threshold})![/bold red]")

tavily_counter = SimpleCallCounter()
