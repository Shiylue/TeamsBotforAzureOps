from __future__ import annotations

import asyncio

from azureops_bot.command_router import CommandRouter
from azureops_bot.config import Settings
from azureops_bot.providers.mock import MockAzureOpsProvider


def build_router() -> CommandRouter:
    settings = Settings(
        AZUREOPS_PROVIDER="mock",
        AZUREOPS_ALLOWED_SUBSCRIPTIONS="sub-prod-001,sub-shared-001",
        AZUREOPS_ALLOWED_RESOURCE_GROUPS="rg-core,rg-platform",
    )
    return CommandRouter(MockAzureOpsProvider(settings), settings)


def test_scope_command() -> None:
    response = asyncio.run(build_router().handle("/azure scope"))
    assert "Subscriptions: sub-prod-001, sub-shared-001" in response


def test_vm_status_command() -> None:
    response = asyncio.run(build_router().handle("/azure vm status vm-jump-01"))
    assert "VM status: vm-jump-01" in response
    assert "Private IP: 10.10.1.4" in response


def test_aks_health_command() -> None:
    response = asyncio.run(build_router().handle("/azure aks health aks-platform-prod"))
    assert "AKS health: aks-platform-prod" in response
    assert "systempool: 3/3 Ready" in response
