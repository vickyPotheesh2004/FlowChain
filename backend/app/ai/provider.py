"""Optional model-provider boundary.

The application remains operational without a model key. Deterministic services and
evidence retrieval never depend on this module.
"""
from dataclasses import dataclass

from app.core.config import get_settings


@dataclass(frozen=True)
class ProviderStatus:
    available: bool
    provider: str
    model: str
    reason: str | None = None


def provider_status() -> ProviderStatus:
    settings = get_settings()
    if not settings.openrouter_api_key:
        return ProviderStatus(False, "openrouter", settings.openrouter_model, "OPENROUTER_API_KEY is not configured")
    return ProviderStatus(True, "openrouter", settings.openrouter_model)

