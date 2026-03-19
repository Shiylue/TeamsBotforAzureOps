from __future__ import annotations

from azureops_bot.config import Settings
from azureops_bot.models import (
    AksHealth,
    AksSummary,
    MetricPoint,
    VmCpuReport,
    VmStatus,
    VmSummary,
)
from azureops_bot.providers.base import AzureOpsProvider


class MockAzureOpsProvider(AzureOpsProvider):
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    async def get_scope(self) -> str:
        subscriptions = ", ".join(self._settings.allowed_subscriptions) or "(none)"
        resource_groups = ", ".join(self._settings.allowed_resource_groups) or "(none)"
        return (
            "Current scope\n"
            f"- Subscriptions: {subscriptions}\n"
            f"- Resource groups: {resource_groups}\n"
            f"- Provider: {self._settings.provider}"
        )

    async def list_vms(self) -> list[VmSummary]:
        return [
            VmSummary(
                name="vm-jump-01",
                subscription_id="sub-prod-001",
                resource_group="rg-core",
                region="eastasia",
                power_state="VM running",
            ),
            VmSummary(
                name="vm-batch-02",
                subscription_id="sub-shared-001",
                resource_group="rg-platform",
                region="southeastasia",
                power_state="VM deallocated",
            ),
        ]

    async def get_vm_status(self, vm_name: str) -> VmStatus | None:
        data = {
            "vm-jump-01": VmStatus(
                name="vm-jump-01",
                subscription_id="sub-prod-001",
                resource_group="rg-core",
                region="eastasia",
                power_state="VM running",
                size="Standard_B2ms",
                private_ip="10.10.1.4",
                os_type="Linux",
            ),
            "vm-batch-02": VmStatus(
                name="vm-batch-02",
                subscription_id="sub-shared-001",
                resource_group="rg-platform",
                region="southeastasia",
                power_state="VM deallocated",
                size="Standard_D4s_v5",
                private_ip="10.20.3.18",
                os_type="Windows",
            ),
        }
        return data.get(vm_name)

    async def get_vm_cpu(self, vm_name: str, window: str) -> VmCpuReport | None:
        if vm_name != "vm-jump-01":
            return None
        points = [
            MetricPoint(timestamp="2026-03-19T08:00:00Z", value=19.5),
            MetricPoint(timestamp="2026-03-19T08:15:00Z", value=42.0),
            MetricPoint(timestamp="2026-03-19T08:30:00Z", value=37.6),
            MetricPoint(timestamp="2026-03-19T08:45:00Z", value=24.1),
        ]
        return VmCpuReport(
            name=vm_name,
            window=window,
            average_percent=30.8,
            peak_percent=42.0,
            points=points,
        )

    async def list_aks_clusters(self) -> list[AksSummary]:
        return [
            AksSummary(
                name="aks-platform-prod",
                subscription_id="sub-prod-001",
                resource_group="rg-core",
                region="eastasia",
                kubernetes_version="1.29.5",
                provisioning_state="Succeeded",
            ),
        ]

    async def get_aks_health(self, cluster_name: str) -> AksHealth | None:
        if cluster_name != "aks-platform-prod":
            return None
        return AksHealth(
            name=cluster_name,
            subscription_id="sub-prod-001",
            resource_group="rg-core",
            kubernetes_version="1.29.5",
            provisioning_state="Succeeded",
            node_pool_states=[
                "systempool: 3/3 Ready",
                "userpool: 5/5 Ready",
            ],
            alerts=[
                "No Sev 0/1 alerts in the last 24h",
                "One warning alert: high node CPU on userpool",
            ],
        )
