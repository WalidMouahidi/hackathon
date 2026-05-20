from __future__ import annotations

import time
from collections import defaultdict, deque

from app.config import get_settings

_WINDOW_SECONDS = 60
_REQUEST_LOG: dict[str, deque[float]] = defaultdict(deque)
_SUSPICIOUS_LOG: dict[str, deque[float]] = defaultdict(deque)


def _prune(entries: deque[float], now: float) -> None:
    while entries and now - entries[0] > _WINDOW_SECONDS:
        entries.popleft()


def check_rate_limit(user_ip: str, is_suspicious: bool) -> dict:
    settings = get_settings()
    now = time.time()

    regular = _REQUEST_LOG[user_ip]
    suspicious = _SUSPICIOUS_LOG[user_ip]
    _prune(regular, now)
    _prune(suspicious, now)

    if len(regular) >= settings.max_requests_per_minute:
        return {
            "allowed": False,
            "reason": "rate_limit_exceeded",
            "retry_after_seconds": _WINDOW_SECONDS,
        }

    if is_suspicious and len(suspicious) >= settings.max_suspicious_requests_per_minute:
        return {
            "allowed": False,
            "reason": "suspicious_rate_limit_exceeded",
            "retry_after_seconds": _WINDOW_SECONDS,
        }

    regular.append(now)
    if is_suspicious:
        suspicious.append(now)

    return {"allowed": True, "reason": "ok", "retry_after_seconds": 0}

