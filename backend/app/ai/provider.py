"""Optional model-provider boundary.

The application remains operational without a model key. Deterministic services and
evidence retrieval never depend on this module.
"""
from dataclasses import dataclass
import httpx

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


async def structured_interpretation(system_prompt: str, user_prompt: str) -> dict | None:
    """Optional interpretation call. Deterministic workflows continue if unavailable."""
    settings = get_settings()
    if not settings.openrouter_api_key:
        return None
    headers = {"Authorization": f"Bearer {settings.openrouter_api_key}", "Content-Type": "application/json"}
    body = {"model": settings.openrouter_model, "temperature": 0, "messages": [{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}], "response_format": {"type": "json_object"}}
    async with httpx.AsyncClient(timeout=20.0) as client:
        response = await client.post(f"{settings.openrouter_base_url}/chat/completions", headers=headers, json=body)
        response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"]
    import json
    return json.loads(content)

