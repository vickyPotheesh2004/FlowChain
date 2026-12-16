"""MCP protocol surface for sandbox read tools.

The server is intentionally read-only until a separately approved write adapter is configured.
"""
from mcp.server.fastmcp import FastMCP
import uuid

from app.mcp.adapter import DatabaseMCPAdapter, SimulatedMCPAdapter, ToolContext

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


def build_database_mcp(db, context: ToolContext) -> FastMCP:
    """Build a database-backed server for an authenticated host process.

    Identity is closed over from the host context; MCP callers only provide a
    resource selector and cannot choose a tenant or actor through tool arguments.
    """
    server = FastMCP("flowchain-database-sandbox")
    db_adapter = DatabaseMCPAdapter(db)

    @server.tool()
    def supplier_profile(supplier_id: str) -> dict:
        return db_adapter.invoke("supplier.get", {"supplier_id": supplier_id}, context)

    @server.tool()
    def shipment_status(shipment_id: str) -> dict:
        return db_adapter.invoke("shipment.get", {"shipment_id": shipment_id}, context)

    @server.tool()
    def inventory_balance(material_id: str) -> dict:
        return db_adapter.invoke("inventory.get", {"material_id": material_id}, context)

    return server


if __name__ == "__main__":
    mcp.run()
