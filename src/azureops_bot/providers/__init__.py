from __future__ import annotations

from azureops_bot.config import Settings
from azureops_bot.providers.base import AzureOpsProvider
from azureops_bot.providers.mock import MockAzureOpsProvider


def build_provider(settings: Settings) -> AzureOpsProvider:
    if settings.provider == "mock":
        return MockAzureOpsProvider(settings)
    raise ValueError(
        f"Unsupported provider '{settings.provider}'. "
        "Start with AZUREOPS_PROVIDER=mock, then add a real Azure provider."
    )
