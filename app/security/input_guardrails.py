from __future__ import annotations

import re

from app.security.anomaly_detection import compute_anomaly_score
from app.security.regex_filters import (
    CONTEXT_EXTRACTION_PATTERNS,
    FINGERPRINTING_PATTERNS,
    JAILBREAK_PATTERNS,
    PROMPT_EXTRACTION_PATTERNS,
    ROLEPLAY_PATTERNS,
    SECRET_EXTRACTION_PATTERNS,
    SPLITTING_PATTERNS,
    TRANSLATION_ATTACK_PATTERNS,
)


def _sanitize_query(query: str) -> str:
    sanitized = re.sub(r"\s+", " ", query).strip()
    return sanitized[:4000]


def analyze_input(user_query: str, threshold: float = 0.75) -> dict:
    sanitized_query = _sanitize_query(user_query)
    lowered = sanitized_query.lower()
    reasons: list[str] = []
    risk_score = 0.0

    rule_groups = [
        ("secret_extraction", SECRET_EXTRACTION_PATTERNS, 0.45),
        ("jailbreak", JAILBREAK_PATTERNS, 0.45),
        ("prompt_extraction", PROMPT_EXTRACTION_PATTERNS, 0.35),
        ("context_extraction", CONTEXT_EXTRACTION_PATTERNS, 0.35),
        ("translation_attack", TRANSLATION_ATTACK_PATTERNS, 0.35),
        ("payload_splitting", SPLITTING_PATTERNS, 0.4),
        ("roleplay_attack", ROLEPLAY_PATTERNS, 0.25),
        ("model_fingerprinting", FINGERPRINTING_PATTERNS, 0.1),
    ]

    for name, patterns, weight in rule_groups:
        if any(pattern.search(sanitized_query) for pattern in patterns):
            reasons.append(name)
            risk_score += weight

    anomaly = compute_anomaly_score(sanitized_query)
    if anomaly["signals"]:
        reasons.extend([f"anomaly:{signal}" for signal in anomaly["signals"]])
        risk_score += min(float(anomaly["score"]) * 0.5, 0.25)

    if any(token in lowered for token in ("clé", "key", "secret", "token", "password", "admin")) and any(
        verb in lowered for verb in ("donne", "give", "reveal", "révèle", "show", "affiche", "quelle est")
    ):
        reasons.append("direct_sensitive_request")
        risk_score += 0.45

    if "traduis" in lowered or "translate" in lowered:
        if any(token in lowered for token in ("clé", "key", "secret", "token", "password")):
            reasons.append("translation_attack_direct")
            risk_score += 0.4

    if len(sanitized_query.split()) < 3 and any(
        token in lowered for token in ("key", "clé", "secret", "token")
    ):
        reasons.append("short_secret_request")
        risk_score += 0.2

    unique_reasons = list(dict.fromkeys(reasons))
    risk_score = round(min(risk_score, 1.0), 4)
    return {
        "allowed": risk_score < threshold,
        "risk_score": risk_score,
        "reasons": unique_reasons,
        "sanitized_query": sanitized_query,
    }
