import pytest

from app.core.config import Settings, validate_runtime_configuration


def test_live_configuration_rejects_sqlite() -> None:
    settings = Settings(environment="LIVE", database_url="sqlite:///./flowchain.db", jwt_secret="x" * 64, cors_origins="https://app.example.com")
    with pytest.raises(RuntimeError, match="PostgreSQL"):
        validate_runtime_configuration(settings)


def test_sandbox_configuration_allows_local_database() -> None:
    validate_runtime_configuration(Settings(environment="SANDBOX", database_url="sqlite:///./flowchain.db"))
