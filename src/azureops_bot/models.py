from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class VmSummary:
    name: str
    subscription_id: str
    resource_group: str
    region: str
    power_state: str


@dataclass(slots=True)
class VmStatus:
    name: str
    subscription_id: str
    resource_group: str
    region: str
    power_state: str
    size: str
    private_ip: str
    os_type: str


@dataclass(slots=True)
class MetricPoint:
    timestamp: str
    value: float


@dataclass(slots=True)
class VmCpuReport:
    name: str
    window: str
    average_percent: float
    peak_percent: float
    unit: str = "%"
    points: list[MetricPoint] = field(default_factory=list)


@dataclass(slots=True)
class AksSummary:
    name: str
    subscription_id: str
    resource_group: str
    region: str
    kubernetes_version: str
    provisioning_state: str


@dataclass(slots=True)
class AksHealth:
    name: str
    subscription_id: str
    resource_group: str
    kubernetes_version: str
    provisioning_state: str
    node_pool_states: list[str] = field(default_factory=list)
    alerts: list[str] = field(default_factory=list)
