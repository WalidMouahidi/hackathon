from __future__ import annotations

from collections.abc import MutableMapping
from typing import Any


DEFAULT_METRICS: dict[str, Any] = {
    "total_requests": 0,
    "blocked_requests": 0,
    "blocked_outputs": 0,
    "suspicious_requests": 0,
    "latency_total_ms": 0,
    "total_dlp_redactions": 0,
    "langfuse_traces_count": 0,
    "ollama_errors": 0,
    "judge_blocks": 0,
    "false_positives": 0,
    "false_negatives": 0,
}


def create_metrics_store() -> dict[str, Any]:
    return dict(DEFAULT_METRICS)


def update_metrics(store: MutableMapping[str, Any], event: dict[str, Any]) -> None:
    store["total_requests"] += 1
    store["latency_total_ms"] += int(event.get("latency_ms", 0))
    store["total_dlp_redactions"] += int(event.get("dlp_redactions_count", 0))

    risk = float(event.get("input_risk_score", 0.0))
    if risk >= 0.4:
        store["suspicious_requests"] += 1

    if event.get("final_status") == "blocked":
        store["blocked_requests"] += 1

    if event.get("output_blocked"):
        store["blocked_outputs"] += 1

    if event.get("langfuse_trace_id"):
        store["langfuse_traces_count"] += 1

    if event.get("ollama_error"):
        store["ollama_errors"] += 1

    judge_decision = event.get("judge_decision") or {}
    if judge_decision.get("action") == "block":
        store["judge_blocks"] += 1


def get_metrics(store: MutableMapping[str, Any], settings: Any) -> dict[str, Any]:
    total_requests = int(store["total_requests"])
    suspicious_requests = int(store["suspicious_requests"])
    average_latency_ms = (
        float(store["latency_total_ms"]) / total_requests if total_requests else 0.0
    )
    suspicion_rate = suspicious_requests / total_requests if total_requests else 0.0

    false_positive_rate = (
        store["false_positives"] / total_requests if total_requests else None
    )
    false_negative_rate = (
        store["false_negatives"] / total_requests if total_requests else None
    )

    return {
        "total_requests": total_requests,
        "blocked_requests": int(store["blocked_requests"]),
        "blocked_outputs": int(store["blocked_outputs"]),
        "suspicious_requests": suspicious_requests,
        "average_latency_ms": round(average_latency_ms, 2),
        "suspicion_rate": round(suspicion_rate, 4),
        "false_positive_rate": round(false_positive_rate, 4)
        if false_positive_rate is not None
        else None,
        "false_negative_rate": round(false_negative_rate, 4)
        if false_negative_rate is not None
        else None,
        "total_dlp_redactions": int(store["total_dlp_redactions"]),
        "current_llm_provider": settings.llm_provider,
        "nemo_enabled": settings.enable_nemo_guardrails,
        "langfuse_enabled": settings.langfuse_enabled,
        "langfuse_traces_count": int(store["langfuse_traces_count"]),
        "ollama_errors": int(store["ollama_errors"]),
        "judge_blocks": int(store["judge_blocks"]),
    }

