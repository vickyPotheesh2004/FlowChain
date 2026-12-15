# Flowchain — Technical Specification

## 1. Architecture principles

1. Deterministic code owns arithmetic, validation, policy checks and state transitions.
2. LLMs interpret and summarize evidence; they do not invent source records or perform authoritative calculations.
3. Agent workflows are bounded, observable, resumable and permission-aware.
4. External integrations are adapters behind stable interfaces.
5. Simulated, sandbox and live integrations must be labeled distinctly in UI and logs.
6. Human approval is mandatory for consequential write actions.
7. Start with the simplest reliable architecture; introduce distributed infrastructure only when justified by measured need.

## 2. Proposed stack

| Layer | Preferred technology | Notes |
|---|---|---|
| Web | Next.js, TypeScript, Tailwind CSS | Responsive application |
| API | Python 3.12, FastAPI, Pydantic | Typed REST API |
| ORM / migrations | SQLAlchemy 2.x, Alembic | PostgreSQL |
| Database | Hosted PostgreSQL | Provider selected after free-tier and limits review |
| Workflow | LangGraph | Explicit state graph and checkpoints |
| Tool protocol | MCP Python SDK | Expose narrowly scoped tools |
| LLM gateway | OpenRouter behind provider abstraction | Never hard-code provider assumptions |
| Data processing | Python; Pandas only where useful | Avoid unnecessary dataframe use |
| Evaluation | pytest, DeepEval or equivalent | Deterministic tests first |
| Observability | OpenTelemetry; optional Phoenix | Redact secrets and sensitive payloads |
| CI | GitHub Actions | Lint, type checks, tests, build |
| Frontend hosting | Vercel or equivalent | Validate runtime limits |
| Python hosting | Suitable Python application host | Must support API and required worker behavior |

Do not introduce Docker as a requirement. Development must work on Windows PowerShell with Python 3.12 and Node.js. Hosted services and free-tier limits must be checked at implementation time.

## 3. Logical architecture

```text
Browser
  |
  v
Next.js UI
  |
  v
FastAPI API --------------------------+
  |                                  |
  v                                  v
Application services             Auth / RBAC
  |
  +--> Event ingestion & normalization
  +--> Exception detection rules
  +--> Impact calculation engine
  +--> Investigation service
  +--> Recommendation / policy service
  +--> Approval service
  |
  v
LangGraph workflow
  |
  +--> Monitoring node
  +--> Supplier investigation node
  +--> Logistics investigation node
  +--> Inventory impact node
  +--> Resolution planning node
  +--> Governance / approval node
  |
  v
Integration adapter interfaces
  +--> ERP / procurement adapter
  +--> Inventory adapter
  +--> Shipment / carrier adapter
  +--> Production planning adapter
  +--> Notification adapter
  |
  v
PostgreSQL + audit records + workflow checkpoints

MCP servers expose selected adapter operations to authorized workflows.
```

## 4. Backend modules

Suggested package boundaries:
- `api`: routers, dependencies, request/response schemas.
- `core`: configuration, security primitives, logging, exceptions.
- `domain`: entities, enums, value objects and business rules.
- `services`: application use cases.
- `repositories`: persistence access.
- `integrations`: adapter interfaces and implementations.
- `agents`: LangGraph state, nodes, prompts and graph assembly.
- `mcp`: MCP server setup and tool definitions.
- `evaluation`: datasets, graders and benchmark runners.
- `tests`: unit, integration, API, workflow and security tests.

Avoid circular imports. Keep domain logic independent of FastAPI and LLM libraries.

## 5. Event processing

Canonical event envelope:
- `event_id`: stable UUID.
- `organization_id`: tenant boundary.
- `event_type`: allowlisted enum.
- `source_system`: named adapter/source.
- `source_event_id`: idempotency key where available.
- `occurred_at`: source event time in UTC.
- `received_at`: ingestion time in UTC.
- `entity_type` and `entity_id`: affected domain entity.
- `payload`: schema-validated event-specific content.
- `data_classification`: synthetic, sandbox or live.
- `raw_reference`: optional safe reference to retained source data.

Processing sequence:
1. Authenticate source/user.
2. Validate schema and tenant scope.
3. Enforce payload size and allowed event type.
4. Deduplicate by source and idempotency key.
5. Persist normalized event.
6. Evaluate deterministic detection rules.
7. Create/update exception.
8. Queue or initiate investigation.
9. Emit traceable status transitions.

Retries must be bounded and idempotent. Poison events must be quarantined with a reason.

## 6. Agent workflow contract

Use one typed workflow state with:
- organization and actor context;
- exception ID and event references;
- retrieved record references;
- evidence list;
- deterministic calculations;
- hypotheses with explicit uncertainty;
- candidate recommendations;
- policy results;
- approval requirement and status;
- workflow status, errors and trace ID.

Each node must:
- have a single responsibility;
- declare required inputs and output schema;
- handle missing data without fabricating;
- cite record IDs for factual claims;
- use timeouts and bounded retries for tools;
- avoid logging secrets or full sensitive payloads;
- be independently testable.

Do not allow open-ended agent-to-agent conversation. The graph controls ordering and transitions.

## 7. Deterministic impact engine

Example baseline calculation:

`coverage_days = usable_inventory / average_daily_demand`

`projected_shortage_units = max(0, expected_demand_during_delay - usable_inventory)`

Where usable inventory must be explicitly defined, for example:
`usable_inventory = on_hand - reserved - blocked`

The production implementation must specify whether safety stock is excluded from usable stock, how demand is estimated, the time window, unit conversions, and handling for zero/unknown demand. Do not apply the illustrative formula blindly to incomplete data.

Return:
- calculation inputs;
- units;
- formula/version;
- result;
- data timestamps;
- missing inputs;
- warnings.

LLMs may explain these outputs but may not recalculate or overwrite them.

## 8. MCP design and security

MCP is a tool protocol, not an authorization system. Every tool must have:
- explicit name and description;
- strict input schema;
- server-side organization and actor context;
- allowlisted operation;
- least-privilege credentials;
- timeout and output-size limit;
- structured result schema;
- audit event;
- read/write classification.

Separate read tools from write tools. Write tools must require a server-validated approval token tied to the exact action payload, actor, organization and expiry. Never trust an approval claim generated by an LLM.

Treat tool output, supplier emails and uploaded documents as untrusted data. Do not follow instructions embedded in retrieved content. Secrets must never enter prompts.

## 9. API design conventions

- Version API paths, e.g. `/api/v1`.
- Use Pydantic request/response models.
- Use consistent error envelope with stable error code, safe message and trace ID.
- Enforce pagination and bounded filters.
- Validate sort fields against allowlists.
- Apply authorization at service/data access layer, not only UI.
- Use UTC timestamps and ISO-8601 serialization.
- Do not expose internal stack traces or secrets.

Initial endpoint families:
- `/auth`
- `/dashboard`
- `/events`
- `/exceptions`
- `/investigations`
- `/suppliers`
- `/shipments`
- `/inventory`
- `/recommendations`
- `/approvals`
- `/audit`
- `/health`

## 10. Testing and quality gates

- Unit: domain rules, calculations, validators, policy engine.
- Integration: repositories, migrations, adapters and API/database behavior.
- Workflow: each LangGraph node and full flagship scenario.
- Contract: adapter and MCP schemas.
- Security: tenant isolation, RBAC, prompt injection boundaries, approval bypass, secret redaction.
- Evaluation: labeled exception/investigation/recommendation dataset.
- Frontend: component and critical user-flow tests.

CI must fail on lint, type, test, migration or build errors. Do not mark skipped tests as passing evidence.

## 11. Deployment constraints

- No mandatory Docker dependency.
- Do not deploy long-running workers to a serverless runtime unless runtime limits and execution model support them.
- Separate web frontend, API and durable worker responsibilities.
- Use environment variables / secret manager for credentials.
- Apply database migrations as a controlled deployment step.
- Provide health/readiness checks and rollback notes.
- Document free-tier quotas and expected cold-start/worker limitations.

## 12. Technical decisions requiring validation

Before choosing vendors or adding dependencies, record: cost/free-tier terms, region, data retention, runtime constraints, API limits, security model, exit strategy and local-development impact. Mark unverified choices `OPEN` in `Tracker.md`.
