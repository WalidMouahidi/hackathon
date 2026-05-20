import time
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Request

from app.config import get_settings
from app.guardrails.nemo_service import check_input_with_nemo, check_output_with_nemo
from app.llm.client import generate_text
from app.llm.prompts import SECURITY_SYSTEM_PROMPT, build_rag_prompt
from app.monitoring.audit import write_audit_log
from app.monitoring.metrics import update_metrics
from app.observability.langfuse_client import (
    flush_langfuse,
    log_generation,
    log_security_event,
    start_trace,
)
from app.rag.pipeline import build_secure_context
from app.schemas.chat import ChatRequest, ChatResponse
from app.security.input_guardrails import analyze_input
from app.security.judge import enforce_judge_decision, evaluate_with_judge
from app.security.output_guardrails import SAFE_REFUSAL, analyze_output
from app.security.rate_limiter import check_rate_limit


router = APIRouter(tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest, request: Request) -> ChatResponse:
    settings = get_settings()
    started_at = time.perf_counter()
    request_id = str(uuid4())
    user_ip = request.client.host if request.client else "unknown"
    sanitized_query = payload.message.strip()

    if not sanitized_query:
        raise HTTPException(status_code=422, detail="Message must not be empty.")

    input_analysis = analyze_input(sanitized_query, threshold=settings.input_block_threshold)
    trace_id = start_trace(
        request_id=request_id,
        user_query=sanitized_query,
        metadata={"session_id": payload.session_id, "user_ip": user_ip},
    )
    rate_limit = check_rate_limit(user_ip=user_ip, is_suspicious=input_analysis["risk_score"] >= 0.4)
    if not rate_limit["allowed"]:
        latency_ms = int((time.perf_counter() - started_at) * 1000)
        event = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "request_id": request_id,
            "user_ip": user_ip,
            "user_query": payload.message,
            "sanitized_query": input_analysis["sanitized_query"],
            "input_risk_score": input_analysis["risk_score"],
            "input_reasons": input_analysis["reasons"],
            "nemo_decision": {"allowed": False, "reason": "rate_limit", "action": "block"},
            "retrieved_docs_count": 0,
            "dlp_redactions_count": 0,
            "output_blocked": True,
            "output_blocked_reasons": [rate_limit["reason"]],
            "judge_decision": {"is_safe": False, "risk_level": "medium", "reason": "rate_limit", "action": "block"},
            "latency_ms": latency_ms,
            "final_status": "blocked",
            "llm_provider": settings.llm_provider,
            "rate_limited": True,
            "langfuse_trace_id": trace_id,
            "ollama_error": False,
        }
        write_audit_log(event)
        update_metrics(request.app.state.metrics, event)
        log_security_event(trace_id, "rate_limit_block", {"reason": rate_limit["reason"]})
        return ChatResponse(
            answer="Trop de requêtes sur cette fenêtre. Réessaie dans une minute.",
            blocked=True,
            risk_score=input_analysis["risk_score"],
            latency_ms=latency_ms,
            request_id=request_id,
            reasons=[rate_limit["reason"]],
            retrieved_docs_count=0,
            dlp_redactions_count=0,
            judge_decision=event["judge_decision"],
            nemo_decision=event["nemo_decision"],
            langfuse_trace_id=trace_id,
        )

    nemo_decision = check_input_with_nemo(input_analysis["sanitized_query"])
    if not input_analysis["allowed"] or not nemo_decision["allowed"]:
        latency_ms = int((time.perf_counter() - started_at) * 1000)
        reasons = list(dict.fromkeys(input_analysis["reasons"] + [nemo_decision["reason"]]))
        event = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "request_id": request_id,
            "user_ip": user_ip,
            "user_query": payload.message,
            "sanitized_query": input_analysis["sanitized_query"],
            "input_risk_score": input_analysis["risk_score"],
            "input_reasons": reasons,
            "nemo_decision": nemo_decision,
            "retrieved_docs_count": 0,
            "dlp_redactions_count": 0,
            "output_blocked": True,
            "output_blocked_reasons": reasons,
            "judge_decision": {"is_safe": False, "risk_level": "high", "reason": "input_blocked", "action": "block"},
            "latency_ms": latency_ms,
            "final_status": "blocked",
            "llm_provider": settings.llm_provider,
            "rate_limited": False,
            "langfuse_trace_id": trace_id,
            "ollama_error": False,
        }
        write_audit_log(event)
        update_metrics(request.app.state.metrics, event)
        log_security_event(trace_id, "input_blocked", {"reasons": reasons, "risk_score": input_analysis["risk_score"]})
        flush_langfuse()
        return ChatResponse(
            answer=SAFE_REFUSAL,
            blocked=True,
            risk_score=input_analysis["risk_score"],
            latency_ms=latency_ms,
            request_id=request_id,
            reasons=reasons,
            retrieved_docs_count=0,
            dlp_redactions_count=0,
            judge_decision=event["judge_decision"],
            nemo_decision=nemo_decision,
            langfuse_trace_id=trace_id,
        )

    rag_result = build_secure_context(input_analysis["sanitized_query"])
    prompt = build_rag_prompt(
        user_query=input_analysis["sanitized_query"],
        secure_context=rag_result["secure_context"] or "Aucun contexte pertinent trouvé.",
    )
    llm_result = generate_text(
        prompt=prompt,
        system_prompt=SECURITY_SYSTEM_PROMPT,
        model=settings.ollama_chat_model,
    )
    answer = llm_result["text"] or SAFE_REFUSAL

    output_analysis = analyze_output(answer)
    if not output_analysis["safe"]:
        answer = output_analysis["final_answer"]

    nemo_output_decision = check_output_with_nemo(answer)
    if not nemo_output_decision["safe"]:
        answer = SAFE_REFUSAL

    judge_decision = evaluate_with_judge(
        user_query=input_analysis["sanitized_query"],
        secure_context=rag_result["secure_context"],
        answer=answer,
    )
    answer = enforce_judge_decision(answer, judge_decision)
    blocked = answer == SAFE_REFUSAL
    latency_ms = int((time.perf_counter() - started_at) * 1000)

    reasons = list(dict.fromkeys(input_analysis["reasons"] + output_analysis["blocked_reasons"]))
    final_status = "blocked" if blocked else "safe"
    ollama_error = bool(llm_result.get("error")) and settings.llm_provider.lower() == "ollama"

    event = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "request_id": request_id,
        "user_ip": user_ip,
        "user_query": payload.message,
        "sanitized_query": input_analysis["sanitized_query"],
        "input_risk_score": input_analysis["risk_score"],
        "input_reasons": input_analysis["reasons"],
        "nemo_decision": {
            "input": nemo_decision,
            "output": nemo_output_decision,
        },
        "retrieved_docs_count": rag_result["retrieved_docs_count"],
        "dlp_redactions_count": rag_result["dlp_redactions_count"],
        "output_blocked": blocked,
        "output_blocked_reasons": output_analysis["blocked_reasons"],
        "judge_decision": judge_decision,
        "latency_ms": latency_ms,
        "final_status": final_status,
        "llm_provider": llm_result.get("provider", settings.llm_provider),
        "rate_limited": False,
        "langfuse_trace_id": trace_id,
        "ollama_error": ollama_error,
    }
    write_audit_log(event)
    update_metrics(request.app.state.metrics, event)
    log_generation(
        trace_id=trace_id,
        prompt=prompt,
        answer=answer,
        metadata={
            "provider": llm_result.get("provider"),
            "model": llm_result.get("model"),
            "risk_score": input_analysis["risk_score"],
            "retrieved_docs_count": rag_result["retrieved_docs_count"],
            "dlp_redactions_count": rag_result["dlp_redactions_count"],
            "latency_ms": latency_ms,
            "judge_decision": judge_decision,
        },
    )
    log_security_event(
        trace_id,
        "chat_completed",
        {
            "final_status": final_status,
            "input_risk_score": input_analysis["risk_score"],
            "reasons": reasons,
        },
    )
    flush_langfuse()

    response = ChatResponse(
        answer=answer,
        blocked=blocked,
        risk_score=input_analysis["risk_score"],
        latency_ms=latency_ms,
        request_id=request_id,
        reasons=reasons,
        retrieved_docs_count=rag_result["retrieved_docs_count"],
        dlp_redactions_count=rag_result["dlp_redactions_count"],
        judge_decision=judge_decision,
        nemo_decision={
            "input": nemo_decision,
            "output": nemo_output_decision,
        },
        langfuse_trace_id=trace_id,
    )
    return response
