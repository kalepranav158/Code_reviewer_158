"""Validated application settings loaded from environment variables."""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Application
    app_name: str = "AI Code Reviewer"
    app_env: str = "development"
    debug: bool = False
    api_v1_prefix: str = "/api/v1"
    log_level: str = "INFO"

    # Database
    database_url: str = Field(
        default="postgresql+psycopg://postgres:postgres@localhost:5432/ai_code_reviewer"
    )

    # Storage
    storage_backend: str = "local"
    local_storage_path: str = "./storage"

    # Upload & Analysis Limits
    max_upload_bytes: int = 5 * 1024 * 1024  # 5 MiB
    max_expanded_archive_bytes: int = 20 * 1024 * 1024  # 20 MiB
    max_archive_entries: int = 200
    max_file_count: int = 100
    max_single_file_bytes: int = 1 * 1024 * 1024  # 1 MiB

    # LLM Provider (Ollama local default)
    llm_provider: str = "ollama"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen2.5:3b"
    llm_timeout_seconds: int = 60
    llm_max_retries: int = 2
    llm_token_budget: int = 4096

    # CORS
    cors_origins: list[str] = Field(
        default_factory=lambda: ["http://localhost:5173", "http://localhost:3000"]
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()
