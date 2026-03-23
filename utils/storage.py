"""
Read and write helpers for analyses.json and feedback_log.csv.
All agents use these functions instead of touching files directly.
"""

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional

import pandas as pd

# Paths relative to the project root
_ROOT = Path(__file__).parent.parent
ANALYSES_PATH = _ROOT / "data" / "analyses.json"
FEEDBACK_PATH = _ROOT / "data" / "feedback_log.csv"
SEED_ANALYSES_PATH = _ROOT / "demo" / "seed_analyses.json"


def load_analyses() -> list[dict]:
    """
    Load all saved property analyses.
    Merges seed_analyses.json (demo data) with any live analyses saved in
    data/analyses.json, so the demo always has pre-populated cards to show.
    """
    analyses = []

    # Load seed demo data first (so it shows up in the list)
    if SEED_ANALYSES_PATH.exists():
        try:
            with open(SEED_ANALYSES_PATH, "r") as f:
                seed = json.load(f)
            analyses.extend(seed)
        except (json.JSONDecodeError, IOError):
            pass

    # Load live analyses
    if ANALYSES_PATH.exists():
        try:
            with open(ANALYSES_PATH, "r") as f:
                live = json.load(f)
            analyses.extend(live)
        except (json.JSONDecodeError, IOError):
            pass

    return analyses


def save_analysis(analysis: dict) -> str:
    """
    Append a new property analysis snapshot to analyses.json.
    Assigns a unique analysis_id if one is not already set.
    Returns the analysis_id.
    """
    if "analysis_id" not in analysis:
        analysis["analysis_id"] = str(uuid.uuid4())[:8]
    if "created_at" not in analysis:
        analysis["created_at"] = datetime.utcnow().isoformat()

    existing = []
    if ANALYSES_PATH.exists():
        try:
            with open(ANALYSES_PATH, "r") as f:
                existing = json.load(f)
        except (json.JSONDecodeError, IOError):
            existing = []

    existing.append(analysis)
    with open(ANALYSES_PATH, "w") as f:
        json.dump(existing, f, indent=2)

    return analysis["analysis_id"]


def get_analysis_by_id(analysis_id: str) -> Optional[dict]:
    """
    Retrieve a single analysis by its ID.
    Searches both seed data and live analyses.
    Returns None if not found.
    """
    for analysis in load_analyses():
        if analysis.get("analysis_id") == analysis_id:
            return analysis
    return None


def load_feedback() -> pd.DataFrame:
    """
    Load all feedback submissions as a DataFrame.
    Returns an empty DataFrame with correct columns if the file is missing or empty.
    """
    columns = ["submitted_at", "type", "priority", "summary", "original_input"]
    if not FEEDBACK_PATH.exists():
        return pd.DataFrame(columns=columns)
    try:
        df = pd.read_csv(FEEDBACK_PATH)
        if df.empty:
            return pd.DataFrame(columns=columns)
        return df
    except (pd.errors.EmptyDataError, IOError):
        return pd.DataFrame(columns=columns)


def save_feedback(entry: dict) -> None:
    """
    Append a single feedback entry as a new row in feedback_log.csv.
    Creates the file with headers if it does not exist.
    """
    df_existing = load_feedback()
    df_new = pd.DataFrame([entry])
    df_combined = pd.concat([df_existing, df_new], ignore_index=True)
    df_combined.to_csv(FEEDBACK_PATH, index=False)
