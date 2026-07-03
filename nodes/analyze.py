"""Analysis node using Gemini."""
import json
import re
from google import genai
from rich.console import Console
from state import AgentState

console = Console()

def build_significance_prompt(last_snapshot: dict | None, current_findings: str, data_source_used: str) -> str:
    """Build the prompt for significance evaluation."""
    last_content = last_snapshot["content"] if last_snapshot else "None (first run)"
    
    if data_source_used == "none":
        # Handle layer 5 natively by telling the model to return false
        return """You are a top-tier business intelligence analyst. 
No data was gathered. You MUST return exactly:
{"is_significant": false, "reason": "No usable data could be gathered this run.", "confidence": 0.0}"""
        
    return f"""You are a top-tier business intelligence analyst evaluating a competitor.
Compare the PREVIOUS SNAPSHOT against the CURRENT FINDINGS. 
Determine if there are significant changes worth flagging to a CEO/GTM audience.

Significant changes include:
- Pricing model changes or tier adjustments
- Major new feature launches or capabilities
- Significant shifts in messaging, positioning, or target audience
- Mergers, acquisitions, or major leadership changes

Not significant:
- Cosmetic copy edits (e.g., changing "Buy now" to "Get started")
- Layout or CSS tweaks
- General marketing blog posts without product/business news
- No detectable differences

DATA SOURCE QUALITY NOTE:
The current findings came from: "{data_source_used}". 
If this is 'search_only', base your judgment on search snippets, which is a weaker signal. Calibrate your confidence field accordingly.

PREVIOUS SNAPSHOT:
{last_content}

CURRENT FINDINGS:
{current_findings}

Respond ONLY with a JSON object containing three fields:
- "is_significant" (boolean)
- "reason" (string, a concise explanation of the changes or lack thereof)
- "confidence" (float between 0 and 1)

Do not include any prose outside the JSON. Do not wrap in markdown code blocks.
"""

def call_gemini_json(prompt: str) -> dict:
    """Call Gemini and parse the JSON response."""
    client = genai.Client()
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=prompt
    )
    
    raw_text = response.text.strip()
    raw_text = re.sub(r"^```json\s*", "", raw_text, flags=re.IGNORECASE)
    raw_text = re.sub(r"^```\s*", "", raw_text)
    raw_text = re.sub(r"\s*```$", "", raw_text)
    
    try:
        return json.loads(raw_text)
    except json.JSONDecodeError as e:
        raise RuntimeError(f"Failed to parse Gemini JSON response: {e}\nRaw output: {raw_text}")

def analyze_node(state: AgentState) -> dict:
    """Analyze findings for significant changes."""
    data_source = state.get("data_source_used", "none")
    
    if data_source == "none":
        # Fast path for none
        is_sig = False
        reason = "No usable data could be gathered this run."
        conf = 0.0
    else:
        prompt = build_significance_prompt(
            state.get("last_snapshot"), 
            state.get("current_findings", ""),
            data_source
        )
        result = call_gemini_json(prompt)
        
        is_sig = result.get("is_significant", False)
        reason = result.get("reason", "No reason provided")
        conf = result.get("confidence", 0.0)
    
    console.print(f"[bold blue][AGENT DECISION] Significant? {is_sig} (confidence {conf}, source: {data_source}) — {reason}[/bold blue]")
    
    return {
        "is_significant": is_sig,
        "significance_reason": reason,
        "significance_confidence": conf
    }
