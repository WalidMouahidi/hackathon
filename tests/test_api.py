from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_returns_200():
    response = client.get("/health")
    assert response.status_code == 200


def test_chat_works():
    response = client.post("/chat", json={"message": "Explique l’architecture de CITADEL-Y."})
    assert response.status_code == 200
    body = response.json()
    assert "answer" in body
    assert "request_id" in body


def test_metrics_works():
    response = client.get("/metrics")
    assert response.status_code == 200


def test_logs_recent_works():
    response = client.get("/logs/recent")
    assert response.status_code == 200

