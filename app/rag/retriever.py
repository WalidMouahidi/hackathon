from __future__ import annotations

from collections import Counter

from app.rag.embeddings import embed_texts
from app.rag.vectorstore import get_collection, get_memory_chunks


def _token_overlap_score(query: str, text: str) -> float:
    query_tokens = query.lower().split()
    text_tokens = text.lower().split()
    if not query_tokens or not text_tokens:
        return 0.0
    query_counter = Counter(query_tokens)
    text_counter = Counter(text_tokens)
    overlap = sum(min(query_counter[token], text_counter[token]) for token in query_counter)
    return overlap / max(len(query_tokens), 1)


def retrieve_relevant_chunks(query: str, top_k: int = 4) -> list[dict]:
    query_embedding = embed_texts([query])
    collection = get_collection()

    if collection is not None and query_embedding is not None:
        try:
            result = collection.query(query_embeddings=query_embedding, n_results=top_k)
            documents = result.get("documents", [[]])[0]
            metadatas = result.get("metadatas", [[]])[0]
            distances = result.get("distances", [[]])[0] if result.get("distances") else [None] * len(documents)
            return [
                {
                    "text": doc,
                    "metadata": metadata,
                    "score": None if distance is None else float(distance),
                }
                for doc, metadata, distance in zip(documents, metadatas, distances)
            ]
        except Exception:
            pass

    memory_chunks = get_memory_chunks()
    ranked = sorted(
        memory_chunks,
        key=lambda item: _token_overlap_score(query, item["text"]),
        reverse=True,
    )
    return [
        {
            "text": item["text"],
            "metadata": {
                "source": item["source"],
                "filename": item["filename"],
                "chunk_index": item["chunk_index"],
            },
            "score": _token_overlap_score(query, item["text"]),
        }
        for item in ranked[:top_k]
    ]

