"""Central configuration — all env vars in one place (pydantic-settings).

EMBEDDING_DIM is authoritative: it MUST match the VECTOR(...) column in the
migration and the dimensionality of the configured EMBEDDING_MODEL. The
Embedder implementation asserts this at load time.
"""
from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Database
    database_url: str = "postgresql+asyncpg://counselos:counselos@localhost:5432/counselos"
    sync_database_url: str = "postgresql+psycopg://counselos:counselos@localhost:5432/counselos"

    # Redis / Celery
    redis_url: str = "redis://localhost:6379/0"

    # Auth
    jwt_secret: str = "change-me"
    jwt_expire_minutes: int = 480
    jwt_algorithm: str = "HS256"

    # Embeddings (LOCAL)
    embedding_model: str = "BAAI/bge-small-en-v1.5"
    embedding_dim: int = 384
    embedding_query_prefix: str = (
        "Represent this sentence for searching relevant passages:"
    )

    # Retrieval
    retrieval_k: int = 8
    relevance_threshold: float = 0.30
    chunk_tokens: int = 800
    chunk_overlap: int = 100

    # LLM
    llm_provider: str = "anthropic"  # 'anthropic' | 'ollama'
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-sonnet-4-5"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.1:8b"

    # Storage
    storage_dir: str = "./storage"

    # CORS
    cors_origins: str = "http://localhost:3000"

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
