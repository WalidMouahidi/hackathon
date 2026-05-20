from __future__ import annotations


def chunk_text(text: str, chunk_size: int = 600, overlap: int = 100) -> list[str]:
    normalized = " ".join(text.split())
    chunks: list[str] = []
    start = 0
    while start < len(normalized):
        end = start + chunk_size
        chunks.append(normalized[start:end])
        if end >= len(normalized):
            break
        start = max(end - overlap, 0)
    return chunks


def chunk_documents(documents: list[dict], chunk_size: int = 600, overlap: int = 100) -> list[dict]:
    chunked: list[dict] = []
    for document in documents:
        for index, chunk in enumerate(chunk_text(document["text"], chunk_size, overlap)):
            chunked.append(
                {
                    "id": f"{document['filename']}::{index}",
                    "text": chunk,
                    "source": document["source"],
                    "filename": document["filename"],
                    "chunk_index": index,
                }
            )
    return chunked

