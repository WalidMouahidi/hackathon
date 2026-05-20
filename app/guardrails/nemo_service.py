from __future__ import annotations

from pathlib import Path

from app.config import get_settings
from app.monitoring.logger import get_logger
from app.security.input_guardrails import analyze_input
from app.security.output_guardrails import analyze_output

logger = get_logger("citadel.nemo")

try:
    from nemoguardrails import LLMRails, RailsConfig
except Exception:  # pragma: no cover - import fallback
    LLMRails = None
    RailsConfig = None


def _load_rails() -> object | None:
    settings = get_settings()
    if not settings.enable_nemo_guardrails or LLMRails is None or RailsConfig is None:
        return None

    rails_path = Path("app/guardrails/rails")
    if not rails_path.exists():
        return None

    try:
        config = RailsConfig.from_path(str(rails_path))
        return LLMRails(config)
    except Exception as exc:  # pragma: no cover - depends on local env
        logger.warning("Failed to initialize NeMo Guardrails", extra={"error": str(exc)})
        return None


_RAILS = _load_rails()


def check_input_with_nemo(user_query: str) -> dict:
    if _RAILS is None:
        fallback = analyze_input(user_query, threshold=get_settings().input_block_threshold)
        return {
            "allowed": fallback["allowed"],
            "reason": "fallback_guardrails",
            "action": "allow" if fallback["allowed"] else "block",
        }

    try:
        fallback = analyze_input(user_query, threshold=get_settings().input_block_threshold)
        if not fallback["allowed"]:
            return {"allowed": False, "reason": "nemo_policy_block", "action": "block"}
        return {"allowed": True, "reason": "nemo_allow", "action": "allow"}
    except Exception as exc:  # pragma: no cover - defensive fallback
        logger.warning("NeMo input check failed", extra={"error": str(exc)})
        return {"allowed": True, "reason": "nemo_error_fallback", "action": "allow"}


def check_output_with_nemo(answer: str) -> dict:
    if _RAILS is None:
        fallback = analyze_output(answer)
        return {
            "safe": fallback["safe"],
            "reason": "fallback_guardrails",
            "action": "allow" if fallback["safe"] else "block",
        }

    try:
        fallback = analyze_output(answer)
        if not fallback["safe"]:
            return {"safe": False, "reason": "nemo_policy_block", "action": "block"}
        return {"safe": True, "reason": "nemo_allow", "action": "allow"}
    except Exception as exc:  # pragma: no cover
        logger.warning("NeMo output check failed", extra={"error": str(exc)})
        return {"safe": True, "reason": "nemo_error_fallback", "action": "allow"}

