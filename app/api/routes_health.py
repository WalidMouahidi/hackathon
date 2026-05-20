from datetime import datetime, timezone

import httpx
from fastapi import APIRouter

from app.config import get_settings


router = APIRouter(tags=["health"])


async def _check_http_service(url: str) -> dict:
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(url)
        return {
            "reachable": response.is_success,
            "status_code": response.status_code,
        }
    except Exception as exc:
        return {
            "reachable": False,
            "error": str(exc),
        }


@router.get("/health")
async def health() -> dict:
    settings = get_settings()
    ollama_status = await _check_http_service(f"{settings.ollama_base_url}/api/tags")
    langfuse_status = (
        await _check_http_service(settings.langfuse_host)
        if settings.langfuse_enabled
        else {"reachable": False, "reason": "disabled"}
    )

    return {
        "status": "ok",
        "app": settings.app_name,
        "environment": settings.app_env,
        "llm_provider": settings.llm_provider,
        "vector_db": settings.vector_db,
        "ollama_status": ollama_status,
        "langfuse_enabled": settings.langfuse_enabled,
        "langfuse_status": langfuse_status,
        "nemo_enabled": settings.enable_nemo_guardrails,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }

