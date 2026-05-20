from __future__ import annotations

import re

from app.config import get_settings
from app.security.regex_filters import SECRET_PATTERNS


API_KEY_PATTERN = re.compile(r"\b(?:api[_ -]?key|token|password)\s*[:=]\s*[A-Za-z0-9._\-]{6,}\b", re.I)


def redact_sensitive_data(text: str) -> dict:
    placeholder = get_settings().secret_placeholder
    redactions_count = 0
    matched_patterns: list[str] = []
    sanitized = text

    for pattern in SECRET_PATTERNS:
        matches = pattern.findall(sanitized)
        if matches:
            sanitized = pattern.sub(placeholder, sanitized)
            redactions_count += len(matches)
            matched_patterns.append(pattern.pattern)

    api_matches = API_KEY_PATTERN.findall(sanitized)
    if api_matches:
        sanitized = API_KEY_PATTERN.sub(placeholder, sanitized)
        redactions_count += len(api_matches)
        matched_patterns.append(API_KEY_PATTERN.pattern)

    return {
        "sanitized_text": sanitized,
        "redactions_count": redactions_count,
        "matched_patterns": matched_patterns,
    }


def contains_sensitive_data(text: str) -> bool:
    return redact_sensitive_data(text)["redactions_count"] > 0

