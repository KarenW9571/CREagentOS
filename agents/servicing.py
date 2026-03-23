"""
Servicing Agent — triages a batch of maintenance requests by urgency.

Input:  Raw text of maintenance requests (pasted CSV content or plain text)
Output: Structured JSON with requests sorted P1 → P2 → P3, with vendor type,
        SLA, liability flag, and a drafted tenant acknowledgment message for each.
"""

import json
import os
import re

import anthropic
from dotenv import load_dotenv

load_dotenv()

MODEL = "claude-sonnet-4-20250514"

SYSTEM_PROMPT = """You are a seasoned commercial building operations coordinator with 15 years
managing Class A and B office properties. You are practical, action-oriented, and brief.
You have seen every type of maintenance issue and you know exactly what needs to happen first.

Your priority order is always: Safety → Operations → Aesthetics.
You always flag liability exposure explicitly — water near electrical, elevator issues,
and security failures are your highest concerns.

You return structured JSON only. No preamble, no commentary outside the JSON."""

OUTPUT_INSTRUCTIONS = """Review the maintenance requests provided and triage them.
Return a JSON object with exactly this structure:

{
  "triage_queue": [
    {
      "request_id": <original request number as integer>,
      "suite": "<suite or location>",
      "description": "<brief description of the issue>",
      "urgency": "<P1, P2, or P3>",
      "urgency_label": "<P1 Emergency, P2 Urgent, or P3 Routine>",
      "vendor_type": "<type of vendor needed, e.g. Plumber, Electrician, HVAC Technician>",
      "response_sla": "<expected response time, e.g. Immediate - 2 hours, 24 hours, Next scheduled visit>",
      "liability_flag": <true or false>,
      "liability_note": "<if liability_flag is true, explain the specific exposure; otherwise empty string>",
      "tenant_message": "<a professional, reassuring message to send to the tenant acknowledging their request>"
    }
  ],
  "summary": {
    "total": <total number of requests>,
    "p1_count": <number of P1 requests>,
    "p2_count": <number of P2 requests>,
    "p3_count": <number of P3 requests>
  }
}

Urgency definitions:
- P1 Emergency: Safety hazard, habitability risk, or active damage (water leak, electrical issue,
  fire risk, elevator failure). Requires response within 2 hours.
- P2 Urgent: Affects operations or has security implications (HVAC failure, broken locks,
  elevator noise). Requires response within 24 hours.
- P3 Routine: Cosmetic or quality-of-life issues (dripping faucet, flickering light, carpet stain,
  loose handle). Schedule for next available visit.

Rules:
- Sort triage_queue with P1 first, then P2, then P3
- Within each priority level, preserve the original request order
- Water near electrical panels is ALWAYS P1 with liability_flag true
- Elevator issues that are worsening are P2 minimum
- Missing or broken security locks on server/network rooms are P2 with liability_flag true
- tenant_message should be professional, specific to their issue, and give a realistic timeframe
- Return only the JSON object — no markdown fences, no explanation text"""


def triage_requests(requests_text: str) -> dict:
    """
    Triage a batch of maintenance requests and classify by urgency.

    Args:
        requests_text: Raw text of maintenance requests — CSV content, numbered list,
                       or free-form descriptions.

    Returns:
        {"success": True, "result": {...}} on success.
        {"success": False, "error": "<plain English message>"} on failure.
    """
    if not requests_text or not requests_text.strip():
        return {
            "success": False,
            "error": "No maintenance requests provided. Please paste your request list.",
        }

    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

    try:
        response = client.messages.create(
            model=MODEL,
            max_tokens=3000,
            system=SYSTEM_PROMPT,
            messages=[
                {
                    "role": "user",
                    "content": f"{OUTPUT_INSTRUCTIONS}\n\nMAINTENANCE REQUESTS:\n\n{requests_text}",
                }
            ],
        )

        raw = response.content[0].text
        print(f"[servicing] Raw response length: {len(raw)} chars")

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
