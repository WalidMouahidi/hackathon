from pathlib import Path


def test_dockerfile_exists():
    assert Path("Dockerfile").exists()


def test_docker_compose_exists():
    assert Path("docker-compose.yml").exists()


def test_docker_compose_contains_required_services():
    text = Path("docker-compose.yml").read_text(encoding="utf-8")
    assert "api:" in text
    assert "ollama:" in text
    assert "chroma:" in text
    assert "langfuse:" in text
    assert "postgres-langfuse:" in text


def test_docker_compose_uses_internal_service_urls():
    text = Path("docker-compose.yml").read_text(encoding="utf-8")
    assert "http://ollama:11434" in text
    assert "http://langfuse:3000" in text
    assert "CHROMA_HOST: chroma" in text


def test_env_example_contains_siem_and_chroma_settings():
    text = Path(".env.example").read_text(encoding="utf-8")
    assert "CHROMA_HOST=chroma" in text
    assert "SIEM_ENABLED=true" in text

