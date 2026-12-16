# Flowchain v3 test report

Verification date: 2026-12-15

- `PYTHONPATH=backend pytest -q`: **22 passed**.
- `python -m compileall -q backend/app`: passed.
- Frontend `npx tsc --noEmit`: previously passed.
- Frontend `npm run build`: previously passed.

The test suite covers bearer authentication, forged-header rejection, tenant scoping, deterministic impact, queue execution, approval payload integrity, workflow contracts, recovery calculations, investigation persistence, dashboard search, manual database persistence and the simulated MCP allowlist. Hosted PostgreSQL, load, penetration and external-provider tests require their respective environments and are not represented as local pass results.
