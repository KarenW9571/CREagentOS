"""
Feedback Agent — classifies unresolved user requests for the product team.

Input:  The user's original query and any additional context they added
Output: A classified feedback entry (Bug / Feature Request / Question) with priority
        and a one-sentence summary, saved to feedback_log.csv.
"""

import json
import os
import re
from datetime import datetime

import anthropic
from dotenv import load_dotenv

from utils.storage import save_feedback

load_dotenv()

MODEL = "claude-sonnet-4-20250514"

SYSTEM_PROMPT = """You are a product analyst at a B2B SaaS company that builds AI tools for
commercial real estate teams. Your job is to review user feedback and classify it accurately
so the engineering and product teams can prioritize their backlog.

You are precise, concise, and practical. You return structured JSON only."""

OUTPUT_INSTRUCTIONS = """Classify the user feedback provided. Return a JSON object with
exactly this structure:

{
  "type": "<one of: Bug, Feature Request, Question>",
  "priority": "<one of: P1, P2, P3>",
  "summary": "<a single sentence under 150 characters summarizing what the user needs>"
}

Classification rules:
- Bug: The system did something wrong, returned an error, or produced an incorrect result
- Feature Request: The user wants the system to do something it currently cannot do
- Question: The user is asking how something works or needs clarification

Priority rules:
- P1: Blocks the user from completing their core workflow, data loss risk, or security issue
- P2: Significantly impacts usability but has a workaround; common use case not supported
- P3: Nice-to-have improvement, edge case, or minor inconvenience

Return only the JSON object — no markdown fences, no explanation text"""


def classify_feedback(user_input: str, original_query: str = "") -> dict:
    """
    Classify a piece of user feedback and save it to feedback_log.csv.

    Args:
        user_input: The additional context the user provided in the feedback form.
        original_query: The original query that the agent could not resolve (optional).

    Returns:
        {"success": True, "result": {...}} on success, including the saved entry.
        {"success": False, "error": "<plain English message>"} on failure.
    """
    if not user_input or not user_input.strip():
        return {
            "success": False,
            "error": "No feedback text provided.",
        }

    combined_input = user_input.strip()
    if original_query and original_query.strip():
        combined_input = (
            f"Original query: {original_query.strip()}\n\nUser's feedback: {user_input.strip()}"
        )

    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

    try:
        response = client.messages.create(
            model=MODEL,
            max_tokens=256,
            system=SYSTEM_PROMPT,
            messages=[
                {
                    "role": "user",
                    "content": f"{OUTPUT_INSTRUCTIONS}\n\nFEEDBACK:\n{combined_input}",
                }
            ],
        )

        raw = response.content[0].text
        print(f"[feedback] Raw response: {raw}")

        classification = _parse_json(raw)

        entry = {
            "submitted_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
            "type": classification.get("type", "Question"),
            "priority": classification.get("priority", "P3"),
            "summary": classification.get("summary", user_input[:150]),
            "original_input": user_input[:500],
        }

        save_feedback(entry)
        return {"success": True, "result": entry}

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
        raise ValueError("Could not parse agent response as JSON.")
