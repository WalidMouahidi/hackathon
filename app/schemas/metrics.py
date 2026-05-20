from pydantic import BaseModel


class MetricsResponse(BaseModel):
    total_requests: int
    blocked_requests: int
    blocked_outputs: int
    suspicious_requests: int
    average_latency_ms: float
    suspicion_rate: float
    false_positive_rate: float | None = None
    false_negative_rate: float | None = None
    total_dlp_redactions: int
    current_llm_provider: str
    nemo_enabled: bool
    langfuse_enabled: bool
    langfuse_traces_count: int | None = None
    ollama_errors: int
    judge_blocks: int

