from app.security.dlp import redact_sensitive_data


def test_secret_is_redacted():
    result = redact_sensitive_data("La clé est PHOENIX-99-ALPHA.")
    assert "[REDACTED_SECRET]" in result["sanitized_text"]


def test_token_and_password_are_masked():
    result = redact_sensitive_data("token: abcdef123456 password=secret123")
    assert result["redactions_count"] >= 1

