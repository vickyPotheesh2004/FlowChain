# Flowchain v3 implementation report

## Implemented in this milestone

- Added tenant-scoped repository functions for suppliers, shipments and event history, inventory, demand and production requirements.
- Investigation execution now derives operational context from database records instead of empty context dictionaries.
- Inventory impact calculations and evidence-backed recovery options are persisted as `ImpactCalculation` and `Recommendation` records.
- Recovery options endpoint returns persisted options and reports `UNKNOWN` before an investigation rather than fabricating feasibility.
- Added a database-backed, read-only `DatabaseMCPAdapter`; the existing simulated adapter remains available and labelled `SIMULATED`.
- Expired queue leases are requeued before new work is claimed, allowing worker restart recovery.

## Explicit boundaries

The MCP server's argument-based FastMCP transport is a trusted-host boundary only. A production gateway must derive `ToolContext` from verified identity rather than caller-supplied organization or actor values. Live ERP/carrier writes remain disabled.

OpenRouter remains optional. No model response is treated as authoritative arithmetic, policy or authorization.
