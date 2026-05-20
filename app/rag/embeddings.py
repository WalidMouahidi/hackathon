from __future__ import annotations

from typing import Any

from app.config import get_settings
from app.monitoring.logger import get_logger

logger = get_logger("citadel.embeddings")

try:
    from sentence_transformers import SentenceTransformer
except Exception:  # pragma: no cover
    SentenceTransformer = None

_MODEL: Any | None = None


def get_embedding_model() -> Any | None:
    global _MODEL
    if _MODEL is not None:
        return _MODEL

    settings = get_settings()
    if SentenceTransformer is None:
        return None

    try:
        _MODEL = SentenceTransformer(settings.embedding_model)
        return _MODEL
    except Exception as exc:  # pragma: no cover
        logger.warning("Failed to load embedding model", extra={"error": str(exc)})
        return None


def embed_texts(texts: list[str]) -> list[list[float]] | None:
    model = get_embedding_model()
    if model is None:
        return None
    vectors = model.encode(texts, normalize_embeddings=True)
    return [list(map(float, row)) for row in vectors]

