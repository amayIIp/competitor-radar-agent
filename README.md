# Competitor Radar Agent

Autonomous competitor intelligence agent that never hard-fails. Using LangGraph orchestration, Gemini reasoning, Tavily search, and a 5-layer cascading fallback scraping chain, this agent retrieves competitor insights, diffs them against SQLite historical runs, and outputs an executive summary—dynamically reacting to bot-protections and failures without crashing.

## Architecture

```text
load_memory → gather → analyze --[conditional]--> flag | skip
                             |
                             +-- flag → save_memory
                             |
                             +-- skip → save_memory
                                                |
                                                v
                                           synthesize → END

// Inside the `gather` node (5-Layer Fallback Chain):
Layer 1: Tavily Extract (server-side DOM fetch)
   ↓ if blocked/fails
Layer 2: Stealth Browser Screenshot + OCR (Playwright + Tesseract)
   ↓ if missing/fails
Layer 3: Raw HTTP Scrape (Requests + BeautifulSoup)
   ↓ if blocked/fails
Layer 4: Tavily Search Only (news/mentions snippets)
   ↓ if network dead
Layer 5: Explicit "No Data" (graceful fallback)
```

**Verification note:** This agent was tested end-to-end including full fallback-chain exhaustion (Layer 1 -> 5) before being pushed.

## Demo

[Demo video link here]

## Setup Instructions

1. **Clone the repository:**
   ```bash
   git clone https://github.com/amayIIp/competitor-radar-agent.git
   cd competitor-radar-agent
   ```
2. **Set up virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Install Playwright Chromium browser:**
   ```bash
   playwright install chromium
   ```
5. **Install Tesseract OCR (Optional for Layer 2):**
   *   Ubuntu: `sudo apt install tesseract-ocr`
   *   Mac: `brew install tesseract`
   *   *(If not installed, the app detects its absence and gracefully skips Layer 2).*
6. **Set up Environment Variables:**
   Copy `.env.example` to `.env` and fill in your API keys (both have generous free tiers):
   *   `GEMINI_API_KEY`: [Google AI Studio](https://aistudio.google.com/)
   *   `TAVILY_API_KEY`: [Tavily](https://tavily.com/)
7. **Configure Competitors:**
   Open `config.py` and replace the placeholder competitor names and URLs with your actual targets.
8. **Seed the database:**
   ```bash
   python seed_demo_data.py
   ```

## Running the Agent

```bash
python main.py
```

### What You'll See in the Console:
*   `[FALLBACK]`: A color-coded trail showing exactly which data gathering layer is currently attempting extraction, succeeding, or gracefully failing down the cascade.
*   `[AGENT DECISION]`: Gemini's JSON-parsed determination of whether the findings are significant (including a confidence score calibrated to the data source layer used).
*   `[RATE LIMIT]`: If Tavily's free tier is hit too aggressively, you will see exponential backoff retry messages instead of a crash.

## Design Decisions

*   **LangGraph over basic loops:** A state machine allows structural resilience and decoupled retry/routing logic without messy, deeply nested `try/except` spaghetti in a single script.
*   **Fallback chain in the tool layer:** Keeping the cascade inside the `gather` node guarantees that `gather` *always* succeeds (even at Layer 5). This vastly simplifies the graph's edges, removing infinite loops while ensuring a report is always generated.
*   **SQLite over JSON:** Required for genuine time-series diffing (snapshot history) and persistent logging (flags) across multiple runs, ensuring the LLM has a durable context window.
*   **Open-ended Significance Judgment:** Instead of brittle keyword-matching (e.g., `if "pricing" in text`), Gemini is given interpretive latitude via a targeted prompt to deduce context and semantic shifts, producing a JSON object with strict `is_significant` and `confidence` fields.

## Known Limitations

*   Highly sophisticated bot-protected sites (e.g., Cloudflare Enterprise) may force the agent down to lower-confidence layers (like Layer 4 Search Only).
*   Layer 2 OCR text extraction accuracy is dependent on page layout and render quality.
*   The Tavily free tier rate limits will cap the total number of competitors you can run concurrently in a single burst.
*   Natural run time for a single competitor across 1-2 layers is approximately 15 seconds. Heavy exhaustion (all 5 layers failing) can extend this, which is a consideration for tight demo windows.
