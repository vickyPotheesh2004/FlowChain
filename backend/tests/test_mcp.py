import uuid
import pytest

from app.mcp.adapter import SimulatedMCPAdapter, ToolContext


def test_simulated_mcp_is_allowlisted_and_tenant_aware() -> None:
    adapter = SimulatedMCPAdapter()
    result = adapter.invoke("inventory.get", {"material_id": "m-1"}, ToolContext(uuid.uuid4(), uuid.uuid4()))
    assert result["status"] == "SIMULATED"
    with pytest.raises(PermissionError):
        adapter.invoke("inventory.write", {}, ToolContext(uuid.uuid4(), uuid.uuid4()))
