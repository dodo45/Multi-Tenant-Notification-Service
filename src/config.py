"""Application configuration."""
from functools import lru_cache
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment."""

    # Database
    database_url: str = Field(
        default="postgresql://postgres:postgres@localhost:5432/notification_db",
        env="DATABASE_URL",
    )

    # Redis (for Celery broker and optional rate limiting)
    # Use memory:// or set CELERY_TASK_ALWAYS_EAGER=1 for standalone (no Redis)
    redis_url: str = Field(
        default="redis://localhost:6379/0",
        env="REDIS_URL",
    )
    use_standalone: bool = Field(default=False, env="USE_STANDALONE")
    task_always_eager: bool = Field(default=False, env="CELERY_TASK_ALWAYS_EAGER")

    # API
    api_prefix: str = "/api/v1"
    secret_key: str = Field(default="change-me-in-production", env="SECRET_KEY")

    # Rate Limiting (per tenant)
    rate_limit_requests: int = Field(default=100, env="RATE_LIMIT_REQUESTS")
    rate_limit_window_seconds: int = Field(default=60, env="RATE_LIMIT_WINDOW_SECONDS")

    # Retry Configuration
    max_retry_count: int = Field(default=5, env="MAX_RETRY_COUNT")
    retry_base_delay_seconds: float = Field(default=60.0, env="RETRY_BASE_DELAY_SECONDS")
    retry_max_delay_seconds: float = Field(default=3600.0, env="RETRY_MAX_DELAY_SECONDS")
    retry_exponential_base: float = Field(default=2.0, env="RETRY_EXPONENTIAL_BASE")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "ignore"  # Ignore extra env vars (e.g. CELERY_*)


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
