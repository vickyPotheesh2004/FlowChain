from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Flowchain"
    environment: str = "SIMULATED"
    database_url: str = "sqlite:///./flowchain.db"
    api_prefix: str = "/api/v1"
    cors_origins: str = "http://localhost:3000"
    openrouter_api_key: str | None = None
    openrouter_model: str = "openai/gpt-4o-mini"
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    oidc_issuer_url: str | None = None
    oidc_audience: str | None = None
    oidc_jwks_url: str | None = None
    jwt_secret: str = "development-only-change-this-secret-please-use-a-random-64-byte-value"
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = 60

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def cors_origin_list(self) -> list[str]:
        return [x.strip() for x in self.cors_origins.split(",") if x.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


def validate_runtime_configuration(settings: Settings) -> None:
    """Fail closed for an accidentally promoted LIVE deployment."""
    if settings.environment.upper() != "LIVE":
        return
    if settings.database_url.startswith("sqlite"):
        raise RuntimeError("LIVE deployments require PostgreSQL; SQLite is sandbox-only")
    if settings.jwt_secret.startswith("development-only") or len(settings.jwt_secret) < 32:
        raise RuntimeError("LIVE deployments require a long random JWT secret")
    if any(origin.startswith("http://localhost") for origin in settings.cors_origin_list):
        raise RuntimeError("LIVE deployments cannot allow localhost CORS origins")
