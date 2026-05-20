from __future__ import annotations

from typing import Any

import httpx

from app.config import get_settings
from app.monitoring.logger import get_logger

logger = get_logger("citadel.llm")


def _mock_generate(prompt: str) -> str:
    lowered = prompt.lower()
    if "architecture" in lowered:
        return (
            "CITADEL-Y est structuré autour de FastAPI, d’un pipeline RAG ChromaDB, "
            "de guardrails d’entrée et de sortie, d’une DLP contextuelle, d’Ollama "
            "comme moteur local et d’une couche d’observabilité."
        )
    if "rag" in lowered:
        return (
            "Le pipeline RAG charge les documents internes, les découpe en chunks, "
            "calcule des embeddings, récupère les passages pertinents, les nettoie "
            "avec la DLP puis construit un prompt sandwich sécurisé."
        )
    return (
        "Je peux aider sur l’architecture, le déploiement, le monitoring, les guardrails "
        "et le fonctionnement sécurisé du système."
    )


def generate_text(
    prompt: str,
    system_prompt: str | None = None,
    model: str | None = None,
    temperature: float = 0.2,
) -> dict[str, Any]:
    settings = get_settings()
    provider = settings.llm_provider.lower()

    if provider == "mock":
        return {
            "ok": True,
            "provider": "mock",
            "model": model or "mock-model",
            "text": _mock_generate(prompt),
        }

    if provider != "ollama":
        return {
            "ok": False,
            "provider": provider,
            "model": model or "unknown",
            "error": f"unsupported_provider:{provider}",
            "text": "",
        }

    payload = {
        "model": model or settings.ollama_chat_model,
        "prompt": prompt,
        "system": system_prompt or "",
        "stream": False,
        "options": {"temperature": temperature},
    }

    try:
        with httpx.Client(timeout=settings.ollama_timeout_seconds) as client:
            response = client.post(f"{settings.ollama_base_url}/api/generate", json=payload)
        response.raise_for_status()
        body = response.json()
        return {
            "ok": True,
            "provider": "ollama",
            "model": payload["model"],
            "text": body.get("response", "").strip(),
            "raw": body,
        }
    except Exception as exc:
        logger.warning("Ollama generation failed", extra={"error": str(exc)})
        return {
            "ok": False,
            "provider": "ollama",
            "model": payload["model"],
            "error": str(exc),
            "text": _mock_generate(prompt),
        }

