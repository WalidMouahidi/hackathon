from __future__ import annotations

from typing import Any

from app.config import get_settings
from app.monitoring.logger import get_logger

logger = get_logger("citadel.langfuse")

try:
    from langfuse import Langfuse
except Exception:  # pragma: no cover
    Langfuse = None


def get_langfuse_client() -> object | None:
    settings = get_settings()
    if not settings.langfuse_enabled or Langfuse is None:
        return None

    try:
        return Langfuse(
            public_key=settings.langfuse_public_key,
            secret_key=settings.langfuse_secret_key,
            host=settings.langfuse_host,
        )
    except Exception as exc:  # pragma: no cover
        logger.warning("Langfuse initialization failed", extra={"error": str(exc)})
        return None


def start_trace(request_id: str, user_query: str, metadata: dict[str, Any]) -> str | None:
    client = get_langfuse_client()
    if client is None:
        return None
    try:
        client.trace(
            id=request_id,
            name="citadel-chat",
            input={"user_query": user_query},
            metadata=metadata,
        )
        return request_id
    except Exception as exc:  # pragma: no cover
        logger.warning("Langfuse start trace failed", extra={"error": str(exc)})
        return None


def log_generation(trace_id: str | None, prompt: str, answer: str, metadata: dict[str, Any]) -> None:
    client = get_langfuse_client()
    if client is None or not trace_id:
        return
    try:
        client.generation(
            trace_id=trace_id,
            name="llm-generation",
            input=prompt,
            output=answer,
            metadata=metadata,
        )
    except Exception as exc:  # pragma: no cover
        logger.warning("Langfuse generation log failed", extra={"error": str(exc)})


def log_security_event(trace_id: str | None, event_name: str, metadata: dict[str, Any]) -> None:
    client = get_langfuse_client()
    if client is None or not trace_id:
        return
    try:
        client.event(trace_id=trace_id, name=event_name, metadata=metadata)
    except Exception as exc:  # pragma: no cover
        logger.warning("Langfuse event failed", extra={"error": str(exc)})


def flush_langfuse() -> None:
    client = get_langfuse_client()
    if client is None:
        return
    try:
        client.flush()
    except Exception as exc:  # pragma: no cover
        logger.warning("Langfuse flush failed", extra={"error": str(exc)})

