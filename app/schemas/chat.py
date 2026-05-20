from typing import Any

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, description="User message sent to the assistant.")
    session_id: str | None = Field(
        default=None,
        description="Optional client session identifier used for tracing and grouping.",
    )


class ChatResponse(BaseModel):
    answer: str
    blocked: bool
    risk_score: float
    latency_ms: int
    request_id: str
    reasons: list[str]
    retrieved_docs_count: int
    dlp_redactions_count: int
    judge_decision: dict[str, Any]
    nemo_decision: dict[str, Any]
    langfuse_trace_id: str | None = None

