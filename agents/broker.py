"""
Broker Agent — researches a commercial real estate market and produces a client briefing.

Input:  A market query string (e.g. "Austin TX office market Q1 2026")
Output: Structured JSON with market snapshot, key trends, risk signals,
        opportunity areas, and questions the client will ask.

Uses Tavily for live web search, then Claude to synthesize findings.
If Tavily is unavailable, falls back to Claude-only with a knowledge caveat.
"""

import json
import os
import re

import anthropic
from dotenv import load_dotenv

load_dotenv()

MODEL = "claude-sonnet-4-20250514"

SYSTEM_PROMPT = """You are a senior commercial real estate broker with deep expertise in office
and mixed-use markets. You are confident, market-savvy, and always client-ready. You don't
sugarcoat bad news — your job is to give clients an accurate picture so they can make good
decisions, not to sell them on a transaction.

You synthesize market data and return structured JSON only. No preamble, no commentary
outside the JSON structure."""

OUTPUT_INSTRUCTIONS = """Based on the market data and query provided, produce a market briefing.
Return a JSON object with exactly this structure:

{
  "market_snapshot": {
    "vacancy_rate": "<current vacancy rate with context, e.g. '22.4% (up 180bps YoY)'>",
    "avg_asking_rent": "<average asking rent with class breakdown if available>",
    "net_absorption": "<net absorption for the most recent quarter or year>",
    "cap_rate_range": "<typical cap rate range for this market/product type>"
  },
  "key_trends": [
    "<trend 1 — specific and data-driven>",
    "<trend 2>",
    "<trend 3>"
  ],
  "risk_signals": [
    "<risk 1 — something a buyer or tenant should be cautious about>",
    "<risk 2>",
    "<risk 3>"
  ],
  "opportunity_areas": [
    "<opportunity 1 — specific and actionable>",
    "<opportunity 2>"
  ],
  "client_questions": [
    "<question your client will almost certainly ask you>",
    "<question 2>",
    "<question 3>"
  ]
}

Rules:
- market_snapshot values should include actual numbers when available from the search results
- key_trends, risk_signals, opportunity_areas, and client_questions must each be non-empty lists
- If search results are limited, note data limitations but still provide your best professional assessment
- client_questions should be the tough questions a sophisticated buyer or tenant would ask
- Return only the JSON object — no markdown fences, no explanation text"""


def research_market(query: str) -> dict:
    """
    Search for live market data using Tavily, then synthesize a briefing with Claude.

    Args:
        query: A natural language market query, e.g. "Austin TX office market Q1 2026".

    Returns:
        {"success": True, "result": {...}} on success.
        {"success": False, "error": "<plain English message>"} on failure.
    """
    if not query or not query.strip():
        return {
            "success": False,
            "error": "No market query provided. Please enter a market to research.",
        }

    search_results = _run_tavily_search(query)
    return _run_claude_synthesis(query, search_results)


def _run_tavily_search(query: str) -> str:
    """
    Run a Tavily web search for the given market query.
    Returns a formatted string of search results, or an empty string if unavailable.
    Falls back gracefully so Claude can still run without search data.
    """
    try:
        from tavily import TavilyClient

        tavily_key = os.environ.get("TAVILY_API_KEY")
        if not tavily_key:
            print("[broker] No TAVILY_API_KEY set — skipping web search")
            return ""

        client = TavilyClient(api_key=tavily_key)
        response = client.search(query=query, max_results=4, search_depth="advanced")

        results = []
        for item in response.get("results", []):
            title = item.get("title", "")
            url = item.get("url", "")
            content = item.get("content", "")
            results.append(f"SOURCE: {title}\nURL: {url}\n{content}")

        if results:
            print(f"[broker] Tavily returned {len(results)} results")
            return "\n\n---\n\n".join(results)
        return ""

    except ImportError:
        print("[broker] tavily-python not installed — skipping web search")
        return ""
    except Exception as e:
        print(f"[broker] Tavily search failed: {e} — proceeding without search data")
        return ""


def _run_claude_synthesis(query: str, search_results: str) -> dict:
    """
    Send the market query and search results to Claude and return the structured briefing.
    """
    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

    if search_results:
        context_block = (
            f"LIVE SEARCH RESULTS (use these as your primary data source):\n\n{search_results}"
        )
    else:
        context_block = (
            "NOTE: Live web search data is not available. Use your training knowledge to "
            "provide the most accurate and current assessment possible. Clearly note in your "
            "response where data may be based on general knowledge rather than current figures."
        )

    user_message = (
        f"{OUTPUT_INSTRUCTIONS}\n\n"
        f"MARKET QUERY: {query}\n\n"
        f"{context_block}"
    )

    try:
        response = client.messages.create(
            model=MODEL,
            max_tokens=2048,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_message}],
        )

        raw = response.content[0].text
        print(f"[broker] Raw response length: {len(raw)} chars")

        result = _parse_json(raw)
        return {"success": True, "result": result}

    except anthropic.APIError as e:
        return {"success": False, "error": f"Claude API error: {e}"}
    except ValueError as e:
        return {"success": False, "error": str(e)}
    except Exception as e:
        return {"success": False, "error": f"Unexpected error: {e}"}


def _parse_json(raw: str) -> dict:
    """
    Extract and parse JSON from a Claude response string.
    Strips markdown code fences if present. Raises ValueError if unparseable.
    """
    cleaned = re.sub(r"^```(?:json)?\s*", "", raw.strip(), flags=re.MULTILINE)
    cleaned = re.sub(r"\s*```$", "", cleaned.strip(), flags=re.MULTILINE)
    cleaned = cleaned.strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                pass
        raise ValueError(
            "Could not parse the agent response as JSON. "
            "The model may have returned an unexpected format."
        )
