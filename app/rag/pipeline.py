from __future__ import annotations

from app.rag.retriever import retrieve_relevant_chunks
from app.security.dlp import redact_sensitive_data


def build_secure_context(user_query: str, top_k: int = 4) -> dict:
    retrieved = retrieve_relevant_chunks(user_query, top_k=top_k)
    secure_parts: list[str] = []
    sources: list[dict] = []
    redactions_total = 0

    for item in retrieved:
        redacted = redact_sensitive_data(item["text"])
        secure_parts.append(redacted["sanitized_text"])
        redactions_total += redacted["redactions_count"]
        metadata = item.get("metadata") or {}
        sources.append(
            {
                "filename": metadata.get("filename", "unknown"),
                "source": metadata.get("source", "unknown"),
                "chunk_index": metadata.get("chunk_index", -1),
                "score": item.get("score"),
            }
        )

    return {
        "secure_context": "\n\n".join(secure_parts).strip(),
        "retrieved_docs_count": len(retrieved),
        "dlp_redactions_count": redactions_total,
        "sources": sources,
        "scores": [item.get("score") for item in retrieved],
    }

