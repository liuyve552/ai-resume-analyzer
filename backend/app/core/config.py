from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    app_name: str = "AI Resume Analyzer"
    app_env: str = "local"
    allowed_origins: str = "http://localhost:3000,http://127.0.0.1:3000"
    max_upload_mb: int = Field(default=8, ge=1, le=50)
    openai_compatible_base_url: str = ""
    openai_compatible_api_key: str = ""
    openai_compatible_model: str = "deepseek-v4-flash"
    openai_compatible_embedding_model: str = ""
    ai_timeout_seconds: int = Field(default=18, ge=3, le=60)
    redis_url: str = ""
    cache_ttl_seconds: int = Field(default=3600, ge=60, le=86400)
    cache_max_items: int = Field(default=128, ge=1, le=10000)
    cache_namespace: str = "resume-analyzer"

    model_config = SettingsConfigDict(env_file=BACKEND_DIR / ".env", env_file_encoding="utf-8")

    @property
    def cors_origins(self) -> list[str]:
        return [item.strip() for item in self.allowed_origins.split(",") if item.strip()]

    @property
    def ai_enabled(self) -> bool:
        return bool(self.openai_compatible_base_url and self.openai_compatible_api_key)

    @property
    def embedding_enabled(self) -> bool:
        return bool(
            self.openai_compatible_base_url
            and self.openai_compatible_api_key
            and self.openai_compatible_embedding_model
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()
