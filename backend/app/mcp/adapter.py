"""Tenant-aware simulated MCP adapter boundary.

The adapter intentionally exposes read-only synthetic records until a real connector
and approval-backed write path are configured.
"""
from dataclasses import dataclass
from typing import Any
import uuid


@dataclass(frozen=True)
class ToolContext:
    organization_id: uuid.UUID
    actor_user_id: uuid.UUID


class SimulatedMCPAdapter:
    status = "SIMULATED"
    _allowed = frozenset({"supplier.get", "purchase_order.get", "shipment.get", "inventory.get", "warehouse.get", "production.get"})

    def invoke(self, tool_name: str, arguments: dict[str, Any], context: ToolContext) -> dict[str, Any]:
        if tool_name not in self._allowed:
            raise PermissionError("Tool is not allowlisted")
        if not context.organization_id or not context.actor_user_id:
            raise PermissionError("Tenant and actor context are required")
        bounded = {str(k): v for k, v in list(arguments.items())[:20]}
        return {"status": self.status, "tool": tool_name, "organization_id": str(context.organization_id), "data": bounded, "source": "synthetic-demo"}
