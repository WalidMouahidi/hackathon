from __future__ import annotations

from pathlib import Path
from typing import Any

from app.config import get_settings
from app.monitoring.logger import get_logger

logger = get_logger("citadel.vectorstore")

try:
    import chromadb
except Exception:  # pragma: no cover
    chromadb = None

_IN_MEMORY_STORE: list[dict[str, Any]] = []


def get_collection() -> Any | None:
    settings = get_settings()
    persist_path = Path(settings.chroma_persist_dir)
    persist_path.mkdir(parents=True, exist_ok=True)

    if chromadb is None:
        return None

    try:
        if settings.chroma_use_http:
            client = chromadb.HttpClient(host=settings.chroma_host, port=settings.chroma_port)
        else:
            client = chromadb.PersistentClient(path=str(persist_path))
        return client.get_or_create_collection(name=settings.chroma_collection_name)
    except Exception as exc:  # pragma: no cover
        logger.warning("Failed to access ChromaDB", extra={"error": str(exc)})
        try:
            client = chromadb.PersistentClient(path=str(persist_path))
            return client.get_or_create_collection(name=settings.chroma_collection_name)
        except Exception as fallback_exc:  # pragma: no cover
            logger.warning("Persistent ChromaDB fallback failed", extra={"error": str(fallback_exc)})
            return None


def store_chunks(chunks: list[dict], embeddings: list[list[float]] | None) -> dict:
    global _IN_MEMORY_STORE
    _IN_MEMORY_STORE = list(chunks)
    collection = get_collection()
    if collection is None or embeddings is None:
        return {"backend": "memory", "inserted": len(chunks)}

    ids = [chunk["id"] for chunk in chunks]
    documents = [chunk["text"] for chunk in chunks]
    metadatas = [
        {
            "source": chunk["source"],
            "filename": chunk["filename"],
            "chunk_index": chunk["chunk_index"],
        }
        for chunk in chunks
    ]

    try:
        existing = collection.get(include=[], ids=ids)
        if existing and existing.get("ids"):
            collection.delete(ids=ids)
    except Exception:
        pass

    collection.add(ids=ids, documents=documents, metadatas=metadatas, embeddings=embeddings)
    return {"backend": "chromadb", "inserted": len(chunks)}


def get_memory_chunks() -> list[dict[str, Any]]:
    return list(_IN_MEMORY_STORE)
