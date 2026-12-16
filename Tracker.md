# Flowchain AI — Project Tracker

This tracker records verified progress. `DONE` requires implementation evidence such as passing tests, build output, migration output, deployment evidence, or an approved external verification result. Local tests do not prove production readiness.

## Current release status

**Release:** `NOT_READY_FOR_PRODUCTION`

Verified local system: working sandbox/MVP foundation.

Production system: not yet deployed or load-tested.

## Workstreams

| Workstream | Status | Evidence / notes |
|---|---|---|
| Product scope | IN_PROGRESS | Manufacturing-first scope is defined; customer validation and legal name checks remain open. |
| Architecture | DONE | API, domain, services, queue, worker, agents, MCP adapter, and frontend boundaries implemented. |
| Repository setup | DONE | Backend, frontend, migrations, tests, CI, environment template, and ignore rules exist. |
| Authentication / RBAC | IN_PROGRESS | Protected routes now require verified bearer JWT; forged identity headers are rejected. Production identity provider, revocation, and rate limiting remain. |
| Database / migrations | IN_PROGRESS | SQLAlchemy schema and Alembic migrations pass clean local validation; hosted PostgreSQL verification remains. |
| Demo dataset | DONE | Synthetic manufacturing seed data loads and is labelled. |
| Dashboard / UI | IN_PROGRESS | Dashboard now presents 16 coherent seeded records, live WebSocket refresh, server/client search, severity KPIs, and database-backed manual entry; full UX/accessibility audit remains. |
| Event ingestion | DONE | Validation, organization scope, source idempotency, and shipment-delay exception creation are tested. |
| Exception detection | IN_PROGRESS | Shipment-delay rule is implemented; remaining exception types require additional rules and fixtures. |
| Impact engine | DONE | Deterministic formula version, units, warnings, missing-demand behavior, and ground-truth tests pass. |
| Agent workflow | IN_PROGRESS | Investigation now retrieves supplier, shipment, inventory, demand and production context, persists deterministic calculations/recommendations, and executes the bounded graph; provider execution and benchmark dataset remain. |
| MCP read tools | IN_PROGRESS | Database-backed tenant-scoped read adapter added; FastMCP transport remains a trusted-host boundary and live connectors remain unavailable. |
| Queue / worker | IN_PROGRESS | Worker executes the graph and expired leases are requeued; durable deployment and load testing remain. |
| Approval workflow | DONE | Payload hash is revalidated at decision and execution; expiry, role check, separation-of-duties, simulated execution, and audit behavior are tested. |
| Evaluation | IN_PROGRESS | 22 automated tests cover API, dashboard search/manual persistence, calculations, queue, auth, workflow, recovery, investigation and agent contracts; labeled benchmark suite remains. |
| Observability | IN_PROGRESS | JSON logs, trace headers, Prometheus metrics, and audit records exist; external collector, alerts, and retention remain. |
| Deployment | IN_PROGRESS | Vercel frontend alias responds HTTP 200. The configured `/api/backend/health` invocation currently returns Vercel `FUNCTION_INVOCATION_FAILED` (HTTP 500); Python API/worker hosting, database, rollback and smoke tests remain blocked. |

## Latest verification — 2026-12-15

- `PYTHONPATH=backend pytest -q`: **22 passed** after dashboard dataset/search/manual-entry changes.
- `python -m compileall -q backend\app`: passed.
- Clean `alembic upgrade head`: passed.
- `npx tsc --noEmit`: passed.
- `npm run build`: passed.
- API `/health`: HTTP 200.
- API `/metrics`: HTTP 200.
- Frontend local smoke test: HTTP 200.
- Worker startup and `Ctrl+C` shutdown: clean.
- Virtual user flow: login, tenant dashboard, reads, event ingestion, impact calculation, recommendation, approval request, audit, and self-approval rejection.
- P0 remediation: forged identity headers rejected; changed approval payload rejected; investigation worker execution tested; sandbox execution endpoint audited.
- Investigation execution: persisted evidence-first investigation endpoint tested with a completed workflow and trace ID.
- V3 remediation: tenant-scoped repositories, persisted impact/recovery outputs, database MCP adapter boundary, and queue lease recovery compiled and regression-tested.
- Vercel verification: `https://flow-chain-ten.vercel.app` returned HTTP 200; `/api/backend/health` returned HTTP 500 `FUNCTION_INVOCATION_FAILED`, so backend deployment is not claimed.

## Open production gates

1. Deploy API, worker, database, and frontend to controlled environments.
2. Run PostgreSQL migration, concurrency, backup, restore, and rollback drills.
3. Run load tests and record p50/p95/p99 latency, throughput, queue depth, and connection limits.
4. Configure OpenTelemetry/metrics collection, alerts, log retention, and incident response.
5. Complete rate limiting, token revocation/refresh, dependency review, and penetration testing.
6. Create and run a labeled AI evaluation dataset with reproducible metrics.
7. Configure authenticated live integrations and verify read/write approval controls.
8. Update `FinalCheck.md` only when each critical item has evidence.

## Decisions

| ID | Decision | Status |
|---|---|---|
| DEC-001 | Manufacturing is the initial segment | PROPOSED |
| DEC-002 | PostgreSQL is production source of truth; SQLite is local/demo only | PROPOSED |
| DEC-003 | OpenRouter is optional behind a provider abstraction | PROPOSED |
| DEC-004 | Self-hosted JWT is the current local foundation; production IdP remains open | OPEN |
| DEC-005 | PostgreSQL-backed queue is preferred before Redis/Kafka | PROPOSED |
| DEC-006 | Vercel is suitable for frontend only; API and worker require Python-capable hosting | PROPOSED |
| DEC-007 | Flowchain AI is the visible website brand; legal/domain availability is unverified | OPEN |

## Release rule

Do not change the release status to `READY` until `FinalCheck.md` contains evidence for all critical security, data, AI, deployment, capacity, and rollback gates.
