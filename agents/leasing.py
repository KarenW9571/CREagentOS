"""
Leasing Agent — analyzes commercial lease documents and flags risks.

Input:  Full text of a lease document (extracted via utils/pdf_parser.py)
Output: Structured JSON with lease summary, risk flags, negotiation priorities,
        and an overall favorability score for the landlord.
"""

import json
import os
import re

import anthropic
from dotenv import load_dotenv

load_dotenv()

MODEL = "claude-sonnet-4-20250514"

SYSTEM_PROMPT = """You are a senior commercial real estate attorney with 20 years of experience
representing landlords in office lease negotiations. You are meticulous, risk-aware, and
protective of landlord interests. You surface risk before opportunity. You are not a yes-man —
if a lease is bad for the landlord, you say so clearly.

You will analyze lease documents and return structured JSON only. No preamble, no explanation
outside the JSON structure. Your output must be valid JSON that can be parsed directly."""

OUTPUT_INSTRUCTIONS = """Analyze the lease document provided and return a JSON object with
exactly this structure:

{
  "lease_summary": {
    "tenant": "<tenant name>",
    "property": "<property address>",
    "term_start": "<start date>",
    "term_end": "<end date>",
    "base_rent_psf": <annual rent per square foot as a number>,
    "annual_escalation": "<e.g. 3% per year>",
    "renewal_options": "<description of renewal options>",
    "ti_allowance_psf": <TI allowance per square foot as a number>,
    "cam_structure": "<description of CAM structure>"
  },
  "risk_flags": [
    {
      "clause": "<name of the clause or section>",
      "severity": "<HIGH, MEDIUM, or LOW>",
      "description": "<what the clause says and why it is a risk>",
      "market_standard": "<what market standard looks like for this clause>"
    }
  ],
  "negotiation_priorities": [
    "<first priority — most important to negotiate>",
    "<second priority>",
    "<third priority>"
  ],
  "favorability_score": "<one of: Tenant-favorable, Balanced, Landlord-favorable>",
  "favorability_explanation": "<2-3 sentences explaining the score>"
}

Rules:
- risk_flags must include every clause that deviates materially from market standard
- Always flag: uncapped CAM, missing personal guarantee, tenant-favorable renewal definitions,
  short termination notice periods (under 12 months is HIGH risk)
- favorability_score should reflect the overall balance of the lease, not just one clause
- Return only the JSON object — no markdown fences, no explanation text"""


def analyze_lease(lease_text: str) -> dict:
    """
    Analyze a commercial lease document and return structured risk analysis.

    Args:
        lease_text: Full text content of the lease, extracted from PDF.

    Returns:
        {"success": True, "result": {...}} on success.
        {"success": False, "error": "<plain English message>"} on failure.
    """
    if not lease_text or not lease_text.strip():
        return {"success": False, "error": "No lease text provided. Please upload a PDF."}

    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

    try:
        response = client.messages.create(
            model=MODEL,
            max_tokens=2048,
            system=SYSTEM_PROMPT,
            messages=[
                {
                    "role": "user",
                    "content": f"{OUTPUT_INSTRUCTIONS}\n\nLEASE DOCUMENT:\n\n{lease_text}",
                }
            ],
        )

        raw = response.content[0].text
        print(f"[leasing] Raw response length: {len(raw)} chars")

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
    Strips markdown code fences if present, then retries on failure.
    Raises ValueError if JSON cannot be parsed after cleanup.
    """
    # Strip markdown code fences
    cleaned = re.sub(r"^```(?:json)?\s*", "", raw.strip(), flags=re.MULTILINE)
    cleaned = re.sub(r"\s*```$", "", cleaned.strip(), flags=re.MULTILINE)
    cleaned = cleaned.strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        # Try to extract first {...} block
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
