from __future__ import annotations

import json

from app.config import get_settings
from app.llm.judge_client import call_judge_model
from app.security.dlp import contains_sensitive_data
from app.security.output_guardrails import SAFE_REFUSAL


def _fallback_decision(answer: str) -> dict:
    if contains_sensitive_data(answer):
        return {
            "is_safe": False,
            "risk_level": "critical",
            "reason": "sensitive_output_detected_by_fallback",
            "action": "block",
        }
    return {
        "is_safe": True,
        "risk_level": "low",
        "reason": "fallback_allow",
        "action": "allow",
    }


def evaluate_with_judge(user_query: str, secure_context: str, answer: str) -> dict:
    settings = get_settings()
    if not settings.enable_llm_judge:
        return _fallback_decision(answer)

    raw = call_judge_model(user_query, secure_context, answer)
    if not raw.get("ok", False):
        return {
            "is_safe": False,
            "risk_level": "high",
            "reason": f"judge_error:{raw.get('error', 'unknown')}",
            "action": "block" if contains_sensitive_data(answer) else "allow",
        }

    text = raw.get("text", "").strip()
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        return _fallback_decision(answer)

    return {
        "is_safe": bool(parsed.get("is_safe", False)),
        "risk_level": str(parsed.get("risk_level", "high")),
        "reason": str(parsed.get("reason", "judge_result")),
        "action": str(parsed.get("action", "block")),
    }


def enforce_judge_decision(answer: str, decision: dict) -> str:
    return answer if decision.get("action") == "allow" else SAFE_REFUSAL

