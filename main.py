"""Main entry point."""
import os
import sys
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
from dotenv import load_dotenv
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

from config import COMPETITORS, DB_PATH, SCREENSHOT_DIR
from db.database import init_db, get_connection, get_layer_usage_summary
from tools.layer2_screenshot_ocr import OCR_AVAILABLE
from graph import build_graph

# Load environment variables
load_dotenv()
console = Console()

def run_for_competitor(competitor: dict, db_path: str) -> str:
    """Run the intelligence agent for a single competitor."""
    initial_state = {
        "competitors": COMPETITORS,
        "current_competitor": competitor["name"],
        "last_snapshot": None,
        "current_findings": None,
        "data_source_used": None,
        "screenshot_path": None,
        "gather_attempts": 0,
        "gather_success": False,
        "is_significant": None,
        "significance_reason": None,
        "significance_confidence": None,
        "flagged_changes": [],
        "final_report": None,
        "db_path": db_path
    }
    
    app = build_graph()
    
    try:
        final_state = app.invoke(initial_state)
        return final_state.get("final_report", "No report generated.")
    except Exception as e:
        console.print(f"[bold red]Graph execution failed for {competitor['name']}: {e}[/bold red]")
        return f"Error analyzing {competitor['name']}."

def run_all(competitors: list[dict], db_path: str) -> list[str]:
    """Run the agent for all competitors."""
    reports = []
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        for comp in competitors:
            task = progress.add_task(f"Analyzing {comp['name']}...", total=None)
            report = run_for_competitor(comp, db_path)
            reports.append(report)
            progress.update(task, completed=True)
            console.print(f"[bold green]Finished analyzing {comp['name']}[/bold green]")
            
    return reports

def write_report(reports: list[str], path: str) -> None:
    """Write combined reports to a file."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    combined = "\n\n---\n\n".join(reports)
    with open(path, "w", encoding="utf-8") as f:
        f.write("# Competitor Intelligence Report\n\n")
        f.write(combined)

def print_layer_usage_summary(db_path: str) -> None:
    """Print a summary of layer usage."""
    conn = get_connection(db_path)
    try:
        summary = get_layer_usage_summary(conn)
    finally:
        conn.close()
        
    table = Table(title="Layer Usage Summary")
    table.add_column("Layer / Data Source", style="cyan")
    table.add_column("Count", justify="right", style="magenta")
    
    for layer, count in summary.items():
        table.add_row(layer, str(count))
        
    console.print("\n")
    console.print(table)
    console.print("\n")

def main():
    """Main execution."""
    if not os.environ.get("GEMINI_API_KEY"):
        console.print("[bold red]GEMINI_API_KEY is missing![/bold red]")
        sys.exit(1)
    if not os.environ.get("TAVILY_API_KEY"):
        console.print("[bold red]TAVILY_API_KEY is missing![/bold red]")
        sys.exit(1)
        
    if not OCR_AVAILABLE:
        console.print("[bold yellow][WARNING] tesseract-ocr not found. Layer 2 (Screenshot OCR) will be skipped.[/bold yellow]")
        
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    os.makedirs(SCREENSHOT_DIR, exist_ok=True)
    init_db(DB_PATH)
    
    reports = run_all(COMPETITORS, DB_PATH)
    
    out_path = os.path.join("output", "report.md")
    write_report(reports, out_path)
    
    print_layer_usage_summary(DB_PATH)
    
    console.print(f"[bold green]Report successfully written to {out_path}[/bold green]\n")
    console.print("=== FINAL REPORT ===")
    for r in reports:
        console.print(r)
        console.print("---")

if __name__ == "__main__":
    main()
