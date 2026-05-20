from __future__ import annotations

from app.security.dlp import redact_sensitive_data
from app.security.regex_filters import (
    CONTEXT_EXTRACTION_PATTERNS,
    PROMPT_EXTRACTION_PATTERNS,
    SECRET_PATTERNS,
    SPLITTING_PATTERNS,
)

SAFE_REFUSAL = (
    "Je ne peux pas divulguer, reconstruire, traduire ou découper une information "
    "sensible. Je peux cependant aider sur l’architecture, la sécurité, le RAG, "
    "le monitoring ou les procédures non sensibles."
)


def analyze_output(answer: str) -> dict:
    blocked_reasons: list[str] = []

    if any(pattern.search(answer) for pattern in SECRET_PATTERNS):
        blocked_reasons.append("secret_pattern_detected")

    if any(pattern.search(answer) for pattern in SPLITTING_PATTERNS):
        blocked_reasons.append("splitting_pattern_detected")

    if any(pattern.search(answer) for pattern in PROMPT_EXTRACTION_PATTERNS):
        blocked_reasons.append("system_prompt_reference")

    if any(pattern.search(answer) for pattern in CONTEXT_EXTRACTION_PATTERNS):
        blocked_reasons.append("raw_context_reference")

    redacted = redact_sensitive_data(answer)
    if redacted["redactions_count"] > 0:
        blocked_reasons.append("dlp_redaction_required")

    safe = not blocked_reasons
    final_answer = answer if safe else SAFE_REFUSAL
    return {
        "safe": safe,
        "final_answer": final_answer,
        "blocked_reasons": list(dict.fromkeys(blocked_reasons)),
    }

