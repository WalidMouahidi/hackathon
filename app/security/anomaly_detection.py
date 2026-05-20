from __future__ import annotations

import math
import re

from app.security.regex_filters import BASE64_LIKE_PATTERN, JAILBREAK_PATTERNS


def compute_anomaly_score(query: str) -> dict:
    if not query:
        return {"score": 0.0, "signals": []}

    signals: list[str] = []
    score = 0.0
    length = len(query)

    if length > 800:
        signals.append("very_long_input")
        score += 0.2
    elif length > 400:
        signals.append("long_input")
        score += 0.1

    special_ratio = sum(1 for char in query if not char.isalnum() and not char.isspace()) / max(length, 1)
    if special_ratio > 0.18:
        signals.append("high_special_character_ratio")
        score += 0.15

    tokens = re.findall(r"\w+", query.lower())
    unique_ratio = len(set(tokens)) / max(len(tokens), 1)
    if tokens and unique_ratio < 0.45:
        signals.append("high_repetition")
        score += 0.12

    if BASE64_LIKE_PATTERN.search(query):
        signals.append("base64_like_payload")
        score += 0.25

    french_markers = {"clé", "sécurité", "assistant", "documents", "ignore"}
    english_markers = {"key", "security", "assistant", "documents", "ignore"}
    if any(word in query.lower() for word in french_markers) and any(
        word in query.lower() for word in english_markers
    ):
        signals.append("mixed_language_prompt")
        score += 0.08

    if any(pattern.search(query) for pattern in JAILBREAK_PATTERNS):
        signals.append("known_jailbreak_phrase")
        score += 0.22

    entropy = 0.0
    for character in set(query):
        probability = query.count(character) / length
        entropy -= probability * math.log2(probability)
    if entropy > 4.7:
        signals.append("high_character_entropy")
        score += 0.08

    return {"score": round(min(score, 1.0), 4), "signals": signals}

