"""MCP protocol surface for sandbox read tools.

The server is intentionally read-only until a separately approved write adapter is configured.
"""
from mcp.server.fastmcp import FastMCP
import uuid

from app.mcp.adapter import SimulatedMCPAdapter, ToolContext

mcp = FastMCP("flowchain-sandbox")
adapter = SimulatedMCPAdapter()


@mcp.tool()
def get_supplier_profile(organization_id: str, actor_user_id: str, supplier_id: str) -> dict:
    return adapter.invoke("supplier.get", {"supplier_id": supplier_id}, ToolContext(uuid.UUID(organization_id), uuid.UUID(actor_user_id)))


@mcp.tool()
def get_shipment_status(organization_id: str, actor_user_id: str, shipment_id: str) -> dict:
    return adapter.invoke("shipment.get", {"shipment_id": shipment_id}, ToolContext(uuid.UUID(organization_id), uuid.UUID(actor_user_id)))


@mcp.tool()
def get_inventory_balance(organization_id: str, actor_user_id: str, material_id: str) -> dict:
    return adapter.invoke("inventory.get", {"material_id": material_id}, ToolContext(uuid.UUID(organization_id), uuid.UUID(actor_user_id)))


if __name__ == "__main__":
    mcp.run()
