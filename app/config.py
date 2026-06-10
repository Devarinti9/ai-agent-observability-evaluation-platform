from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI Agent Observability and Evaluation Platform"
    app_env: str = "development"
    database_url: str = "sqlite:///./agent_observability.db"
    redis_url: str = "redis://localhost:6379/0"
    cache_enabled: bool = True
    otel_service_name: str = "ai-agent-observability-platform"
    otel_console_exporter: bool = False
    otel_exporter_otlp_endpoint: str = ""
    langfuse_enabled: bool = False
    langfuse_public_key: str = ""
    langfuse_secret_key: str = ""
    langfuse_base_url: str = "https://cloud.langfuse.com"

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False, extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
