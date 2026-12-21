from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql://postgres:postgres@localhost:5432/kb"
    answer_model: str = "anthropic:claude-sonnet-5-5"
    embedding_model: str = "BAAI/bge-small-en-v1.5"
    embedding_dim: int = 384
    top_k: int = 5
    min_similarity: float = 0.55
    chunk_chars: int = 700
    chunk_overlap: int = 120


@lru_cache
def get_settings() -> Settings:
    return Settings()
