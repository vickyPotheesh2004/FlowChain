"""Tenant-aware simulated MCP adapter boundary.

The adapter intentionally exposes read-only synthetic records until a real connector
and approval-backed write path are configured.
"""
from dataclasses import dataclass
from typing import Any
import uuid
from sqlalchemy.orm import Session
from app.services.repositories import get_inventory_for_material, get_shipment, get_supplier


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


class DatabaseMCPAdapter:
    """Read-only MCP adapter backed by the application's tenant-scoped repositories.

    The caller must provide a trusted context created by the authenticated host; IDs
    supplied in tool arguments are only resource selectors and never tenant identity.
    """
    status = "SANDBOX"
    _allowed = frozenset({"supplier.get", "shipment.get", "inventory.get"})

    def __init__(self, db: Session):
        self.db = db

    def invoke(self, tool_name: str, arguments: dict[str, Any], context: ToolContext) -> dict[str, Any]:
        if tool_name not in self._allowed or not context.organization_id or not context.actor_user_id:
            raise PermissionError("Tool is not allowlisted or context is incomplete")
        try:
            if tool_name == "supplier.get":
                value = get_supplier(self.db, context.organization_id, uuid.UUID(str(arguments["supplier_id"])))
            elif tool_name == "shipment.get":
                value = get_shipment(self.db, context.organization_id, uuid.UUID(str(arguments["shipment_id"])))
            else:
                value = get_inventory_for_material(self.db, context.organization_id, uuid.UUID(str(arguments["material_id"])))
        except (KeyError, ValueError):
            raise ValueError("Invalid tool input") from None
        if value is None or value == []:
            raise LookupError("Requested record not found")
        return {"status": self.status, "tool": tool_name, "data": value, "source": "flowchain-database"}
