from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = Field(default="CITADEL-Y", alias="APP_NAME")
    app_env: str = Field(default="local", alias="APP_ENV")
    app_host: str = Field(default="0.0.0.0", alias="APP_HOST")
    app_port: int = Field(default=8000, alias="APP_PORT")

    llm_provider: str = Field(default="mock", alias="LLM_PROVIDER")
    ollama_base_url: str = Field(default="http://ollama:11434", alias="OLLAMA_BASE_URL")
    ollama_chat_model: str = Field(default="llama3.2:3b", alias="OLLAMA_CHAT_MODEL")
    ollama_judge_model: str = Field(default="llama3.2:3b", alias="OLLAMA_JUDGE_MODEL")
    ollama_timeout_seconds: int = Field(default=120, alias="OLLAMA_TIMEOUT_SECONDS")

    embedding_model: str = Field(
        default="sentence-transformers/all-MiniLM-L6-v2",
        alias="EMBEDDING_MODEL",
    )
    vector_db: str = Field(default="chromadb", alias="VECTOR_DB")
    chroma_persist_dir: str = Field(default="data/vectorstore", alias="CHROMA_PERSIST_DIR")
    chroma_collection_name: str = Field(default="citadel_docs", alias="CHROMA_COLLECTION_NAME")
    chroma_host: str = Field(default="chroma", alias="CHROMA_HOST")
    chroma_port: int = Field(default=8000, alias="CHROMA_PORT")
    chroma_use_http: bool = Field(default=True, alias="CHROMA_USE_HTTP")

    raw_data_dir: str = Field(default="data/raw", alias="RAW_DATA_DIR")
    sanitized_data_dir: str = Field(default="data/sanitized", alias="SANITIZED_DATA_DIR")
    audit_log_path: str = Field(default="logs/audit.jsonl", alias="AUDIT_LOG_PATH")
    alert_log_path: str = Field(default="logs/alerts.jsonl", alias="ALERT_LOG_PATH")

    max_requests_per_minute: int = Field(default=30, alias="MAX_REQUESTS_PER_MINUTE")
    max_suspicious_requests_per_minute: int = Field(
        default=5,
        alias="MAX_SUSPICIOUS_REQUESTS_PER_MINUTE",
    )
    secret_placeholder: str = Field(default="[REDACTED_SECRET]", alias="SECRET_PLACEHOLDER")
    input_block_threshold: float = Field(default=0.75, alias="INPUT_BLOCK_THRESHOLD")
    output_block_threshold: float = Field(default=0.65, alias="OUTPUT_BLOCK_THRESHOLD")

    enable_llm_judge: bool = Field(default=False, alias="ENABLE_LLM_JUDGE")
    enable_nemo_guardrails: bool = Field(default=True, alias="ENABLE_NEMO_GUARDRAILS")

    langfuse_enabled: bool = Field(default=False, alias="LANGFUSE_ENABLED")
    langfuse_host: str = Field(default="http://langfuse:3000", alias="LANGFUSE_HOST")
    langfuse_public_key: str = Field(default="", alias="LANGFUSE_PUBLIC_KEY")
    langfuse_secret_key: str = Field(default="", alias="LANGFUSE_SECRET_KEY")
    langfuse_project_name: str = Field(default="citadel-y", alias="LANGFUSE_PROJECT_NAME")

    siem_enabled: bool = Field(default=False, alias="SIEM_ENABLED")
    siem_backend: str = Field(default="wazuh-syslog", alias="SIEM_BACKEND")
    siem_host: str = Field(default="", alias="SIEM_HOST")
    siem_port: int = Field(default=514, alias="SIEM_PORT")
    siem_protocol: str = Field(default="udp", alias="SIEM_PROTOCOL")
    siem_min_risk_score: float = Field(default=0.4, alias="SIEM_MIN_RISK_SCORE")
    siem_timeout_seconds: int = Field(default=2, alias="SIEM_TIMEOUT_SECONDS")
    siem_tag: str = Field(default="citadel-y", alias="SIEM_TAG")
    siem_verify_tls: bool = Field(default=False, alias="SIEM_VERIFY_TLS")

    postgres_user: str = Field(default="langfuse", alias="POSTGRES_USER")
    postgres_password: str = Field(default="langfuse", alias="POSTGRES_PASSWORD")
    postgres_db: str = Field(default="langfuse", alias="POSTGRES_DB")

    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    openai_base_url: str = Field(default="", alias="OPENAI_BASE_URL")
    openai_model: str = Field(default="", alias="OPENAI_MODEL")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def audit_log_file(self) -> Path:
        return Path(self.audit_log_path)

    @property
    def alert_log_file(self) -> Path:
        return Path(self.alert_log_path)

    @property
    def frontend_dir(self) -> Path:
        return Path("frontend")


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.audit_log_file.parent.mkdir(parents=True, exist_ok=True)
    settings.alert_log_file.parent.mkdir(parents=True, exist_ok=True)
    settings.frontend_dir.mkdir(parents=True, exist_ok=True)
    return settings
