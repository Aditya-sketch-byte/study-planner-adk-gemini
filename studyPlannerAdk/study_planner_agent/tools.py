import json
import os
from datetime import datetime
from typing import Dict, Any, List


DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
PLANS_PATH = os.path.join(DATA_DIR, "study_plans.json")
PROGRESS_PATH = os.path.join(DATA_DIR, "study_progress.json")


def _ensure_data_dir() -> None:
    os.makedirs(DATA_DIR, exist_ok=True)


def _load_json(path: str) -> Dict[str, Any]:
    if not os.path.exists(path):
        return {}
    with open(path, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}


def _save_json(path: str, data: Dict[str, Any]) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def save_study_plan(user_id: str, plan: Dict[str, Any]) -> Dict[str, Any]:
    """
    Save (or overwrite) the user's study plan.

    Args:
        user_id: Arbitrary identifier, e.g. "demo_user".
        plan: JSON-like dict with keys such as:
              - goals: str
              - timeframe_weeks: int
              - daily_blocks: list of {day, subject, start_time, end_time, focus_topic}
    """
    _ensure_data_dir()
    all_plans = _load_json(PLANS_PATH)
    all_plans[user_id] = {
        "plan": plan,
        "updated_at": datetime.utcnow().isoformat() + "Z",
    }
    _save_json(PLANS_PATH, all_plans)
    return {"status": "ok", "message": "Study plan saved.", "plan_summary": plan}


def load_study_plan(user_id: str) -> Dict[str, Any]:
    """
    Load the latest study plan for this user.

    Returns:
        { status: "ok"/"not_found", plan: {...} or None }
    """
    all_plans = _load_json(PLANS_PATH)
    entry = all_plans.get(user_id)
    if not entry:
        return {"status": "not_found", "plan": None}
    return {"status": "ok", "plan": entry["plan"], "updated_at": entry["updated_at"]}


def log_daily_progress(
    user_id: str,
    date: str,
    completed_blocks: List[str],
    blockers: str = "",
    mood: str = "",
) -> Dict[str, Any]:
    """
    Log daily progress.

    Args:
        user_id: Same id you used for the study plan.
        date: "YYYY-MM-DD". If empty, today is assumed.
        completed_blocks: List of block IDs or short labels the agent decides.
        blockers: Free-text notes about what blocked the user.
        mood: Short mood label, e.g. 'tired', 'focused', 'stressed'.
    """
    _ensure_data_dir()
    if not date:
        date = datetime.utcnow().date().isoformat()

    all_progress = _load_json(PROGRESS_PATH)
    user_log = all_progress.get(user_id, {})

    user_log[date] = {
        "completed_blocks": completed_blocks,
        "blockers": blockers,
        "mood": mood,
        "logged_at": datetime.utcnow().isoformat() + "Z",
    }
    all_progress[user_id] = user_log
    _save_json(PROGRESS_PATH, all_progress)

    return {"status": "ok", "message": f"Progress logged for {date}."}


def read_progress(user_id: str) -> Dict[str, Any]:
    """
    Read all logged progress for a user.
    """
    all_progress = _load_json(PROGRESS_PATH)
    user_log = all_progress.get(user_id, {})
    # Simple aggregate stats for the LLM to use.
    total_days = len(user_log)
    total_blocks = sum(len(day.get("completed_blocks", [])) for day in user_log.values())
    return {
        "status": "ok",
        "total_days_logged": total_days,
        "total_blocks_completed": total_blocks,
        "raw": user_log,
    }
