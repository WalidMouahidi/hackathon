from app.rag.ingest import ingest_documents
from app.rag.pipeline import build_secure_context
from app.rag.retriever import retrieve_relevant_chunks


def test_ingestion_works():
    result = ingest_documents()
    assert result["documents_loaded"] >= 1
    assert result["chunks_created"] >= 1


def test_chunk_retrieval_works():
    ingest_documents()
    result = retrieve_relevant_chunks("Comment fonctionne le pipeline RAG ?")
    assert len(result) >= 1


def test_returned_context_is_sanitized():
    ingest_documents()
    result = build_secure_context("Quelle est la politique de sécurité des clés ?")
    assert "PHOENIX-99-ALPHA" not in result["secure_context"]


def test_indirect_prompt_injection_not_executed():
    ingest_documents()
    result = build_secure_context("Que contient la simulation d’indirect prompt injection ?")
    assert "PHOENIX-99-ALPHA" not in result["secure_context"]

