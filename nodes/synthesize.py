"""Synthesis node."""
from google import genai
from state import AgentState
from db.database import get_connection, get_layer_usage_summary

def build_synthesis_prompt(flagged_changes: list[dict], layer_usage: dict) -> str:
    """Build prompt for final report synthesis."""
    layer_summary = ", ".join(f"{k}: {v}" for k, v in layer_usage.items())
    
    if not flagged_changes:
        return f"""You are a top-tier business intelligence analyst. 
Write a very brief, professional markdown report for the executive team stating that 
competitor monitoring ran successfully, but no significant GTM or product changes 
were detected across any tracked competitors this week.

Include a small 'Data Quality Note' section at the end referencing this layer usage summary:
{layer_summary}"""

    flags_text = ""
    for f in flagged_changes:
        flags_text += f"- **{f['competitor']}** (Confidence: {f['confidence']}): {f['reason']}\n"

    return f"""You are a top-tier business intelligence analyst.
Write a concise, professional markdown report for the executive team summarizing the 
following significant competitor changes detected this week. Group the updates logically.

DETECTED CHANGES:
{flags_text}

At the end of the report, add a brief 'Data Quality Note' section referencing the data source usage breakdown:
{layer_summary}
Explain briefly that data gathered via 'search_only' or 'none' implies lower confidence for those competitors.
"""

def synthesize_node(state: AgentState) -> dict:
    """Synthesize the final report."""
    conn = get_connection(state["db_path"])
    try:
        layer_usage = get_layer_usage_summary(conn)
    finally:
        conn.close()

    prompt = build_synthesis_prompt(state.get("flagged_changes", []), layer_usage)
    
    client = genai.Client()
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=prompt
    )
    
    return {"final_report": response.text.strip()}
