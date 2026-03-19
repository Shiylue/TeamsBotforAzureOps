from __future__ import annotations

from azureops_bot.config import Settings
from azureops_bot.providers.base import AzureOpsProvider


HELP_TEXT = """AzureOps Teams Bot test commands

- /azure help
- /azure scope
- /azure vm list
- /azure vm status <vm-name>
- /azure vm cpu <vm-name> [1h|6h|24h]
- /azure aks list
- /azure aks health <cluster-name>
"""


class CommandRouter:
    def __init__(self, provider: AzureOpsProvider, settings: Settings) -> None:
        self._provider = provider
        self._settings = settings

    async def handle(self, raw_text: str) -> str:
        text = (raw_text or "").strip()
        if not text:
            return HELP_TEXT

        normalized = text.replace("\n", " ").strip()
        if normalized.startswith("/"):
            normalized = normalized[1:]

        tokens = [token for token in normalized.split(" ") if token]
        if not tokens:
            return HELP_TEXT
        if tokens[0].lower() != "azure":
            return "Use `/azure ...` commands. Try `/azure help`."

        if len(tokens) == 1 or tokens[1].lower() == "help":
            return HELP_TEXT

        section = tokens[1].lower()
        if section == "scope":
            return await self._provider.get_scope()

        if section == "vm":
            return await self._handle_vm(tokens[2:])

        if section == "aks":
            return await self._handle_aks(tokens[2:])

        return f"Unsupported command section: {section}\n\n{HELP_TEXT}"

    async def _handle_vm(self, args: list[str]) -> str:
        if not args:
            return "Missing VM subcommand. Try `/azure vm list`."

        action = args[0].lower()
        if action == "list":
            vms = await self._provider.list_vms()
            if not vms:
                return "No VMs found in the configured scope."
            lines = ["VMs in scope"]
            for vm in vms:
                lines.append(
                    f"- {vm.name} | {vm.power_state} | {vm.resource_group} | "
                    f"{vm.subscription_id} | {vm.region}"
                )
            return "\n".join(lines)

        if action == "status":
            if len(args) < 2:
                return "Usage: `/azure vm status <vm-name>`"
            vm = await self._provider.get_vm_status(args[1])
            if vm is None:
                return f"VM `{args[1]}` was not found in the configured scope."
            return (
                f"VM status: {vm.name}\n"
                f"- State: {vm.power_state}\n"
                f"- Subscription: {vm.subscription_id}\n"
                f"- Resource group: {vm.resource_group}\n"
                f"- Region: {vm.region}\n"
                f"- Size: {vm.size}\n"
                f"- OS: {vm.os_type}\n"
                f"- Private IP: {vm.private_ip}"
            )

        if action == "cpu":
            if len(args) < 2:
                return "Usage: `/azure vm cpu <vm-name> [1h|6h|24h]`"
            window = args[2] if len(args) > 2 else self._settings.default_metric_window
            report = await self._provider.get_vm_cpu(args[1], window)
            if report is None:
                return f"No CPU metric data found for VM `{args[1]}`."
            lines = [
                f"CPU report: {report.name} ({report.window})",
                f"- Average: {report.average_percent:.1f}{report.unit}",
                f"- Peak: {report.peak_percent:.1f}{report.unit}",
                "- Samples:",
            ]
            for point in report.points:
                lines.append(f"  {point.timestamp} -> {point.value:.1f}{report.unit}")
            return "\n".join(lines)

        return f"Unsupported VM subcommand: {action}"

    async def _handle_aks(self, args: list[str]) -> str:
        if not args:
            return "Missing AKS subcommand. Try `/azure aks list`."

        action = args[0].lower()
        if action == "list":
            clusters = await self._provider.list_aks_clusters()
            if not clusters:
                return "No AKS clusters found in the configured scope."
            lines = ["AKS clusters in scope"]
            for cluster in clusters:
                lines.append(
                    f"- {cluster.name} | k8s {cluster.kubernetes_version} | "
                    f"{cluster.provisioning_state} | {cluster.resource_group} | "
                    f"{cluster.subscription_id}"
                )
            return "\n".join(lines)

        if action == "health":
            if len(args) < 2:
                return "Usage: `/azure aks health <cluster-name>`"
            cluster = await self._provider.get_aks_health(args[1])
            if cluster is None:
                return f"AKS cluster `{args[1]}` was not found in the configured scope."
            lines = [
                f"AKS health: {cluster.name}",
                f"- Kubernetes version: {cluster.kubernetes_version}",
                f"- Provisioning state: {cluster.provisioning_state}",
                f"- Subscription: {cluster.subscription_id}",
                f"- Resource group: {cluster.resource_group}",
                "- Node pools:",
            ]
            for node_pool_state in cluster.node_pool_states:
                lines.append(f"  {node_pool_state}")
            lines.append("- Alerts:")
            for alert in cluster.alerts:
                lines.append(f"  {alert}")
            return "\n".join(lines)

        return f"Unsupported AKS subcommand: {action}"
