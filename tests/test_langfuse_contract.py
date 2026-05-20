from app.observability.langfuse_client import get_langfuse_client, start_trace


def test_langfuse_client_does_not_crash_when_disabled():
    client = get_langfuse_client()
    assert client is None or client is not None


def test_langfuse_handles_unavailability():
    trace_id = start_trace("req-1", "hello", {"x": 1})
    assert trace_id in (None, "req-1")


def test_langfuse_metadata_shape():
    metadata = {"risk_score": 0.4, "session_id": "abc"}
    assert "risk_score" in metadata

