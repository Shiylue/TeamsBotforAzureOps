from __future__ import annotations

from abc import ABC, abstractmethod

from azureops_bot.models import AksHealth, AksSummary, VmCpuReport, VmStatus, VmSummary


class AzureOpsProvider(ABC):
    @abstractmethod
    async def get_scope(self) -> str:
        raise NotImplementedError

    @abstractmethod
    async def list_vms(self) -> list[VmSummary]:
        raise NotImplementedError

    @abstractmethod
    async def get_vm_status(self, vm_name: str) -> VmStatus | None:
        raise NotImplementedError

    @abstractmethod
    async def get_vm_cpu(self, vm_name: str, window: str) -> VmCpuReport | None:
        raise NotImplementedError

    @abstractmethod
    async def list_aks_clusters(self) -> list[AksSummary]:
        raise NotImplementedError

    @abstractmethod
    async def get_aks_health(self, cluster_name: str) -> AksHealth | None:
        raise NotImplementedError
