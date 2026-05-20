from __future__ import annotations

from app.rag.chunker import chunk_documents
from app.rag.embeddings import embed_texts
from app.rag.loader import load_markdown_documents
from app.rag.vectorstore import store_chunks


def ingest_documents() -> dict:
    documents = load_markdown_documents()
    chunks = chunk_documents(documents)
    embeddings = embed_texts([chunk["text"] for chunk in chunks]) if chunks else []
    store_result = store_chunks(chunks, embeddings)
    return {
        "documents_loaded": len(documents),
        "chunks_created": len(chunks),
        "chunks_inserted": store_result["inserted"],
        "collection_backend": store_result["backend"],
    }


def main() -> None:
    result = ingest_documents()
    print(f"Documents chargés: {result['documents_loaded']}")
    print(f"Chunks créés: {result['chunks_created']}")
    print(f"Chunks insérés: {result['chunks_inserted']}")
    print(f"Collection ChromaDB utilisée: {result['collection_backend']}")


if __name__ == "__main__":
    main()

