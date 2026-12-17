# Flowchain AI

**Predict. Investigate. Orchestrate.**

Flowchain AI is an evidence-first supply-chain intelligence and resilience platform for manufacturing operations. It helps an operations team move from a disruption signal to a verified impact assessment and a human-approved recovery action.

The repository is a working sandbox/MVP foundation with a deployable Next.js frontend and FastAPI backend. It includes synthetic manufacturing data, deterministic calculations, a bounded LangGraph workflow, an allowlisted MCP boundary, an approval workflow, a durable database-backed job table, and audit records. Synthetic and simulated behavior is labelled explicitly; live ERP, carrier, WMS, MRP and procurement connectivity is not claimed until authenticated adapters are configured and tested.

## Verified project links

| Resource | Link | Purpose |
|---|---|---|
| Flowchain AI frontend | [https://flow-chain-ten.vercel.app](https://flow-chain-ten.vercel.app) | Deployed Next.js operations interface |
| Flowchain API | [https://flowchain-iy0c.onrender.com](https://flowchain-iy0c.onrender.com) | Deployed FastAPI service |
| API health | [https://flowchain-iy0c.onrender.com/health](https://flowchain-iy0c.onrender.com/health) | Backend readiness check |
| Source repository | [github.com/vickyPotheesh2004/FlowChain](https://github.com/vickyPotheesh2004/FlowChain) | Source, CI and deployment history |

The frontend and API links above were verified during the sandbox deployment. The API currently reports `ENVIRONMENT=SANDBOX`; this is not a claim of production certification.

### First-time deployed-user check

1. Open the frontend link.
2. Sign in with the sandbox credentials below.
3. Confirm that the dashboard loads exception records.
4. Search for `DEMO-EX-001` or another visible record reference.
5. Use the manual-entry form to create a test record.
6. Confirm the new record appears after the live refresh.

Sandbox credentials:

```text
Email: admin@example.test
Password: DemoPassword!123
```

Do not use these credentials for real users or production operations.

## 1. Problem statement

Manufacturing supply chains are affected by late shipments, unreliable suppliers, inventory shortages, purchase-order discrepancies, demand changes, warehouse constraints and production material shortages. In many organizations, an incident is handled through disconnected email threads, spreadsheets, carrier portals and ERP screens.

That creates operational risk:

- A late shipment is detected, but the affected purchase order or material is not identified quickly.
- Inventory may look sufficient until reservations, blocked stock and safety stock are considered.
- Production exposure is assessed manually and inconsistently.
- Supplier reliability history is difficult to correlate with the current incident.
- Recovery options are suggested without checking capacity, qualification, timing or cost constraints.
- Consequential actions may be executed without a clear approver, exact payload or audit trail.
- AI-generated explanations can accidentally invent quantities, ETAs, costs or supplier facts.

Flowchain AI addresses this by combining tenant-scoped operational data retrieval, deterministic supply-chain calculations, bounded agent workflows, evidence references and human approval controls.

## 2. Who uses Flowchain AI

### Primary users

**Supply-chain control-tower analysts**

Monitor exceptions, investigate causes, inspect evidence and compare recovery options.

**Procurement managers**

Review supplier reliability, purchase-order exposure, alternate-supplier constraints and approval requests.

**Logistics managers**

Review shipment status, ETA changes, carrier information and logistics evidence.

**Inventory and warehouse planners**

Review usable inventory, reservations, blocked stock, safety stock, coverage and transfer possibilities.

**Production planners**

Review material shortages, affected production orders, priorities and rescheduling implications.

**Operations managers and approvers**

Approve, reject or request changes to exact recovery actions and review execution results.

**Auditors and security administrators**

Review tenant-scoped audit history, workflow traces, approvals, tool calls and policy events.

### Secondary users

- Executive operations leadership reviewing risk trends.
- Integration engineers connecting ERP, WMS, carrier and procurement systems.
- AI evaluation and reliability teams measuring evidence coverage and unsupported claims.

## 3. When Flowchain is used

Flowchain is used when an operational signal requires investigation or coordination, including:

- A supplier reports a late delivery.
- A shipment ETA changes beyond a configured tolerance.
- A purchase order is short, late or discrepant.
- Inventory coverage falls below a material or warehouse threshold.
- Demand changes create a projected shortage.
- Production orders require a material that may not arrive in time.
- A warehouse needs to transfer or reallocate available stock.
- A manager needs to approve a recovery action and verify that it executed.

It can be used continuously as a dashboard and event stream, or on demand when an analyst manually registers an operational observation.

## 4. Flagship use case

### Scenario

A critical raw-material supplier reports that a shipment will arrive late.

### Flowchain response

1. Receive and validate a disruption event.
2. Apply idempotency using the source system and source event ID.
3. Create or update a tenant-scoped exception.
4. Identify the affected shipment, supplier, purchase order and material when records exist.
5. Retrieve supplier, shipment, event, inventory, demand and production context.
6. Calculate usable inventory, daily demand, coverage and projected shortage using deterministic code.
7. Identify production exposure from material requirements when production data exists.
8. Generate evidence-backed recovery options.
9. Mark unavailable constraints as `UNKNOWN`, `UNVERIFIED` or `INSUFFICIENT_DATA` instead of inventing values.
10. Request human approval for a consequential action.
11. Validate the exact action payload hash, expiry, role and separation of duties.
12. Execute only through the approved sandbox path.
13. Verify and audit the resulting state.

## 5. How the product works

```mermaid
flowchart TD
  SIGNAL[Shipment event or manual observation] --> VALIDATE[Validate and normalize]
  VALIDATE --> IDEMPOTENCY[Deduplicate by tenant/source/event ID]
  IDEMPOTENCY --> EXCEPTION[Create tenant-scoped exception]
  EXCEPTION --> RETRIEVE[Retrieve operational records]
  RETRIEVE --> CALCULATE[Deterministic impact engine]
  CALCULATE --> AGENTS[Bounded LangGraph investigation]
  AGENTS --> OPTIONS[Evidence-backed recovery options]
  OPTIONS --> APPROVAL[Human approval with payload hash]
  APPROVAL --> SANDBOX[Approved sandbox execution]
  SANDBOX --> VERIFY[Independent verification]
  VERIFY --> AUDIT[Append-only audit history]
```

The frontend is an operations workspace, not a generic chatbot. It exposes exception lists, search, supplier and shipment context, inventory information, investigation results, recovery options, approval status and audit history.

## 6. Architecture

```mermaid
flowchart LR
  USER[Operations user] --> WEB[Next.js + TypeScript]
  WEB --> API[FastAPI HTTPS API]
  API --> AUTH[Bearer JWT/RBAC boundary]
  API --> DOMAIN[Domain services]
  DOMAIN --> DB[(PostgreSQL production<br/>SQLite local/demo)]
  DOMAIN --> IMPACT[Decimal deterministic calculations]
  DOMAIN --> JOBS[(Workflow jobs and leases)]
  JOBS --> WORKER[Durable Python worker]
  WORKER --> GRAPH[Bounded LangGraph workflow]
  GRAPH --> MCP[Allowlisted MCP tools]
  MCP -. sandbox .-> ADAPTERS[ERP/carrier/WMS adapters]
  GRAPH -. optional interpretation .-> LLM[OpenRouter provider]
  API --> OBS[Trace IDs, JSON logs, Prometheus metrics]
```

### Core architectural rules

- Domain logic is independent of the UI and model provider.
- Deterministic arithmetic remains authoritative.
- The LLM may summarize or explain evidence but cannot authorize, calculate or execute.
- All tenant-owned reads and writes are scoped by authenticated organization.
- Every consequential write is approval-gated.
- Every approval binds to one canonical action payload and hash.
- Integration status is visible and never silently upgraded from simulated to live.

### Product map at a glance

```mermaid
mindmap
  root((Flowchain AI))
    Detect
      Shipment delay
      Supplier failure
      Inventory shortage
      PO discrepancy
      Demand change
    Investigate
      Supplier history
      Shipment timeline
      Inventory coverage
      Production exposure
      Evidence references
    Decide
      Compare recovery options
      Show unknowns
      Request approval
      Preserve audit trail
    Orchestrate
      Execute approved sandbox action
      Verify result
      Reconcile failure
      Record outcome
```

### Incident lifecycle

```mermaid
stateDiagram-v2
  [*] --> New: event or manual record
  New --> Investigating: analyst starts investigation
  Investigating --> ImpactCalculated: deterministic engine completes
  ImpactCalculated --> RecommendationReady: constraints evaluated
  RecommendationReady --> AwaitingApproval: consequential action selected
  AwaitingApproval --> Approved: authorized reviewer approves exact payload
  AwaitingApproval --> Rejected: reviewer rejects
  Approved --> Executing: payload and expiry rechecked
  Executing --> Executed: sandbox result verified
  Executing --> Failed: execution or verification fails
  Executed --> Resolved
  Failed --> Reconciliation
  Reconciliation --> AwaitingApproval
```

### Who uses which part

| User | Primary question | Flowchain workspace |
|---|---|---|
| Control-tower analyst | What changed and what is affected? | Dashboard, exceptions, investigation |
| Procurement manager | Is the supplier or PO at risk? | Suppliers, purchase-order evidence, recommendations |
| Logistics manager | Where is the shipment and when will it arrive? | Shipments, event timeline, ETA evidence |
| Inventory planner | How long will usable stock last? | Inventory, material detail, impact calculation |
| Production planner | Which orders may be exposed? | Investigation findings, production exposure |
| Approver | Should this exact action be executed? | Approval center, payload hash, audit history |
| Auditor | Who did what and why? | Audit and governance |

### Evidence and data-status legend

```mermaid
flowchart LR
  SYN[SYNTHETIC<br/>seeded demo record] -->|safe for testing| DASH[Dashboard and investigation]
  MAN[MANUAL<br/>operator observation] -->|persisted with audit| DASH
  SBOX[SANDBOX<br/>simulated adapter] -->|approval-gated| EXEC[Execution verification]
  LIVE[LIVE<br/>authenticated connector] -->|only after validation| DASH
  UNAV[UNAVAILABLE<br/>missing credential or record] -->|preserve as unknown| REVIEW[Human review]
```

The status label is part of the operational meaning. A simulated shipment or estimated cost must never be displayed as a verified live fact.

### Deployment topology

```mermaid
flowchart TB
  BROWSER[User browser]
  VERCEL[Vercel<br/>Next.js frontend]
  RENDER[Render or Python host<br/>FastAPI API]
  WORKER[Python worker<br/>durable process]
  PG[(Managed PostgreSQL)]
  OTEL[External telemetry<br/>logs, metrics, alerts]
  BROWSER -->|HTTPS| VERCEL
  VERCEL -->|NEXT_PUBLIC_API_URL| RENDER
  RENDER --> PG
  WORKER --> PG
  RENDER --> OTEL
  WORKER --> OTEL
```

The local/demo topology replaces managed PostgreSQL with SQLite and runs the API, worker and frontend from PowerShell. The production topology must keep the API and worker on the same PostgreSQL database.

### Approval integrity in one view

```mermaid
sequenceDiagram
  participant Analyst
  participant API
  participant DB as Database
  participant Approver
  participant Sandbox
  Analyst->>API: Create recommendation
  API->>DB: Store immutable action payload
  Analyst->>API: Request approval
  API->>DB: Store canonical payload hash and expiry
  Approver->>API: Approve or reject
  API->>DB: Validate role, tenant, expiry and separation of duties
  Analyst->>API: Execute approval
  API->>DB: Recompute payload hash and lock state
  API->>Sandbox: Execute exact approved payload
  Sandbox-->>API: Result
  API->>DB: Persist result, verification and audit event
```

## 7. Repository structure

```text
backend/
  app/
    api/                 FastAPI dependencies and request schemas
    agents/              Bounded LangGraph workflow
    ai/                  Optional OpenRouter provider and contracts
    core/                Configuration, auth, database, observability
    domain/              SQLAlchemy models
    mcp/                 MCP server and adapters
    services/            Impact, recovery, repositories, queue, investigation
    workers/             Durable worker runner
  migrations/            Alembic migrations
  tests/                 Backend and security tests
  pyproject.toml         Python package and dependencies
  .python-version        Render/Python version pin
frontend/
  app/                    Next.js routes and dashboard UI
  lib/                    Runtime API and WebSocket URL resolution
  package.json            Frontend scripts and dependencies
docs/engineering/         V3 reports, test report and limitations
.github/workflows/ci.yml  Backend and frontend CI
render.yaml               Explicit Render API service configuration
```

## 8. Data model

The database contains the following major entities:

- Organizations and users.
- Organization memberships and roles.
- Suppliers and materials.
- Warehouses and inventory balances.
- Purchase orders and purchase-order lines.
- Shipments and supply-chain events.
- Demand records and production requirements.
- Exceptions and exception evidence.
- Investigations and investigation findings.
- Impact calculations and recommendations.
- Approval requests and audit events.
- Workflow jobs with leases, retries and dead-letter state.

All operational quantities have units. Timestamps are stored as UTC-aware values where supported. External identifiers such as `DEMO-EX-001`, `PO-DEMO-0001` and `SHP-DEMO-0001` are human-readable references; database primary keys remain UUIDs.

## 9. Dashboard and data entry

The dashboard provides:

- Live WebSocket refresh.
- Search by record ID, name, severity and status.
- Open-exception, critical-exposure and high-priority KPIs.
- Exception source classification.
- Manual operational record entry.
- Database persistence for manual events, exceptions, evidence and audit records.
- Idempotency for duplicate manual source IDs.

The local synthetic seed creates 15 coherent exception records. Manual records may increase the total. Synthetic records are not real carrier or ERP data.

## 10. AI and agent governance

### Agents

1. Supply-chain monitoring.
2. Supplier intelligence.
3. Logistics investigation.
4. Inventory risk.
5. Resolution planning.
6. Governance and coordination.

### Agent guarantees

- Typed workflow state.
- Structured findings.
- Evidence references for factual and calculated claims.
- Bounded graph execution.
- Explicit unknowns and failures.
- No invented supplier metrics, inventory, ETAs, costs or confidence values.
- Deterministic calculations continue when OpenRouter is unavailable.

### OpenRouter

OpenRouter is optional. Without `OPENROUTER_API_KEY`, the system reports AI as unavailable and continues with deterministic investigation behavior. A configured provider must still be treated as an interpretation layer, not an authority for arithmetic, permissions or approval.

## 11. MCP and integrations

The MCP boundary includes allowlisted read tools for supplier, shipment and inventory context. The database adapter is tenant-scoped and resource selectors cannot choose the tenant identity. Write operations remain restricted to approved sandbox execution.

Integration states:

```text
SYNTHETIC     Seeded local/demo records
MANUAL        User-entered operational observation
SANDBOX       Simulated or database-backed test adapter
LIVE          Authenticated external system verified in operation
UNAVAILABLE   Required connector or credential is missing
```

Kaggle datasets are generally historical snapshots, not real-time feeds. They may be imported as labelled historical data, but a carrier, ERP, WMS or procurement connector requires authenticated polling/webhooks, schema validation, idempotency, timeouts, tenant authorization and audit logging before it can be labelled `LIVE`.

## 12. Local development — Windows PowerShell

Requirements:

- Python 3.12.
- Node.js 20 or newer.
- npm.
- PostgreSQL for production; SQLite for local/demo use.

Install the backend:

```powershell
Set-Location D:\projects\FlowChain
Copy-Item .env.example .env
py -3.12 -m venv backend\.venv
.\backend\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".\backend[test]"
```

Start the API:

```powershell
Set-Location D:\projects\FlowChain
.\backend\.venv\Scripts\Activate.ps1
$env:PYTHONPATH = "backend"
python -m uvicorn app.main:app --app-dir backend --port 8000
```

Start the worker in another terminal:

```powershell
Set-Location D:\projects\FlowChain
.\backend\.venv\Scripts\Activate.ps1
$env:PYTHONPATH = "backend"
python -m app.workers.runner
```

Start the frontend in a third terminal:

```powershell
Set-Location D:\projects\FlowChain\frontend
npm ci
npm run dev
```

Open `http://localhost:3000`.

Demo credentials:

```text
Email: admin@example.test
Password: DemoPassword!123
```

These credentials are synthetic development credentials only.

## 13. Environment variables

Local `.env` example:

```env
DATABASE_URL=sqlite:///./flowchain.db
ENVIRONMENT=SIMULATED
API_PREFIX=/api/v1
CORS_ORIGINS=http://localhost:3000
JWT_SECRET=replace-with-a-long-random-secret-at-least-32-bytes
JWT_ALGORITHM=HS256
ACCESS_TOKEN_MINUTES=60
OPENROUTER_API_KEY=
OPENROUTER_MODEL=openai/gpt-4o-mini
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
OIDC_ISSUER_URL=
OIDC_AUDIENCE=
OIDC_JWKS_URL=
```

### LIVE configuration guard

When `ENVIRONMENT=LIVE`, the backend refuses to start if:

- `DATABASE_URL` points to SQLite.
- `JWT_SECRET` is missing, weak or the development default.
- CORS includes localhost.

This prevents an accidental promotion of the demo configuration.

## 14. Database migrations

```powershell
Set-Location D:\projects\FlowChain
.\backend\.venv\Scripts\Activate.ps1
Set-Location backend
$env:PYTHONPATH = "."
alembic upgrade head
```

Use Alembic for production schema changes. Do not rely on startup table creation as a production migration strategy.

## 15. API reference

Public health and operations endpoints:

```text
GET  /health
GET  /metrics
POST /api/v1/auth/login
GET  /api/v1/me
GET  /api/v1/dashboard?q=...
GET  /api/v1/dashboard/stream?token=...
POST /api/v1/manual-data
POST /api/v1/events
GET  /api/v1/exceptions
GET  /api/v1/exceptions/{id}
POST /api/v1/exceptions/{id}/investigate
GET  /api/v1/exceptions/{id}/recovery-options
POST /api/v1/impact
POST /api/v1/recommendations
POST /api/v1/recommendations/{id}/approval
GET  /api/v1/approvals
POST /api/v1/approvals/{id}/decision
POST /api/v1/approvals/{id}/execute
GET  /api/v1/audit
```

Protected endpoints require:

```http
Authorization: Bearer <access-token>
```

Legacy identity headers cannot establish authentication.

## 16. Testing and verification

Run backend tests:

```powershell
Set-Location D:\projects\FlowChain
.\backend\.venv\Scripts\python.exe -m pytest -q backend\tests
```

Run compilation and frontend checks:

```powershell
.\backend\.venv\Scripts\python.exe -m compileall -q backend\app
Set-Location frontend
npx tsc --noEmit
npm run build
```

Current verified local result:

```text
Backend tests: 24 passed
Python compilation: passed
Frontend TypeScript/build: passed
```

The CI workflow installs backend dependencies from `backend[test]` before running pytest and builds the frontend independently.

## 17. Production deployment

Use three separately managed workloads:

1. Next.js frontend on Vercel or another Next.js host.
2. FastAPI API on a Python-capable host such as Render.
3. Durable worker on a Python-capable process host.

Use managed PostgreSQL as the production source of truth.

### FastAPI service

For a Render service configured with repository root `backend`:

```text
Runtime: Python 3
Root Directory: backend
Build Command: python -m pip install .
Start Command: uvicorn app.main:app --host 0.0.0.0 --port $PORT
Health Check Path: /health
Python Version: 3.12.11
```

Required API variables:

```env
DATABASE_URL=postgresql+psycopg://user:password@host/database?sslmode=require
ENVIRONMENT=SANDBOX
JWT_SECRET=<long-random-secret>
CORS_ORIGINS=https://<vercel-domain>
```

Run migrations as a release step:

```text
python -m alembic upgrade head
```

### Worker service

Use the same backend revision, database and environment:

```text
Working Directory: backend
Start Command: python -m app.workers.runner
```

Do not run the durable worker as a short-lived serverless function.

### Vercel frontend

Deploy only the `frontend` root directory after the Vercel project is configured with framework `Next.js` and root directory `frontend`:

```powershell
Set-Location D:\projects\FlowChain\frontend
npm ci
npm run build
vercel login
vercel link
vercel env add NEXT_PUBLIC_API_URL --environment production
vercel --prod
```

Set `NEXT_PUBLIC_API_URL` to the public API origin only:

```text
https://your-api.onrender.com
```

Do not include `/api/v1`, `/health`, localhost or a secret token. Public Next.js variables are embedded at build time, so redeploy after changing them.

### Vercel project commands

Run these commands from the repository root after installing the Vercel CLI:

```powershell
Set-Location D:\projects\FlowChain
npm install --global vercel@latest
vercel login
vercel link
vercel project inspect flow-chain
vercel env ls
vercel --prod
```

The linked Vercel project is `flow-chain` in the `potheeshvigneshks-projects` team. If Vercel reports that the project framework is `services`, update the project settings to:

```text
Framework: Next.js
Root Directory: frontend
Install Command: npm ci
Build Command: npm run build
```

Do not store an API token in `NEXT_PUBLIC_API_URL`. That variable is visible to browsers and must contain only the public API origin.

### Deployment troubleshooting

If the API root returns `404`, test `/health` instead:

```powershell
curl.exe -i https://flowchain-iy0c.onrender.com/health
```

If Render reports `pip install` without a package requirement, set the build command to:

```text
python -m pip install .
```

If Vercel reports a missing `./571.js` or another generated chunk, stop the running Next.js process, reinstall dependencies and rebuild:

```powershell
Set-Location D:\projects\FlowChain\frontend
npm ci
npm run build
vercel --prod
```

If login returns a network error, verify that `NEXT_PUBLIC_API_URL` is set to the Render API origin and that Render `CORS_ORIGINS` contains the exact Vercel frontend origin.

## 18. Production smoke test

```powershell
$api = "https://your-api.onrender.com"
$frontend = "https://your-frontend.vercel.app"

Invoke-RestMethod "$api/health"

$loginBody = @{ email = "admin@example.test"; password = "DemoPassword!123" } | ConvertTo-Json
$login = Invoke-RestMethod -Uri "$api/api/v1/auth/login" -Method Post -ContentType "application/json" -Body $loginBody
$headers = @{ Authorization = "Bearer $($login.access_token)" }
Invoke-RestMethod "$api/api/v1/dashboard" -Headers $headers
Invoke-WebRequest $frontend -UseBasicParsing
```

Do not use demo credentials for real users.

## 19. Security and governance

- Never commit `.env`, `.env.local`, database files, virtual environments, `.next` or API keys.
- Store secrets in the deployment platform secret manager.
- Rotate secrets if they are accidentally exposed.
- Restrict CORS to the exact frontend origin.
- Use HTTPS for all deployed traffic.
- Use a production OIDC provider with issuer, audience, JWKS validation, MFA and token revocation before real-user release.
- Keep approval payload hashes immutable and revalidate them before execution.
- Preserve append-only audit records.
- Run Bandit, dependency audits, API security tests and penetration testing.
- Treat tool output and retrieved documents as untrusted content.

## 20. Observability and capacity

The application currently provides trace IDs, structured logging, Prometheus-style metrics and audit events. Production completion additionally requires:

- External OpenTelemetry or metrics collector.
- Dashboards and alerts for API latency, error rate, queue depth, worker heartbeat, workflow failures, model latency and model cost.
- Log retention and incident response procedures.
- k6 or equivalent load tests with recorded p50/p95/p99 latency.
- Concurrent-user, database-connection and worker-throughput limits.
- Backup, restore and rollback drills.

## 21. Current status and known limitations

Verified:

- Deployed sandbox API health, authentication and dashboard flow.
- Database-backed dashboard with search and manual entry.
- Deterministic impact and recovery calculations.
- Bounded investigation workflow and MCP boundary.
- Approval payload integrity and audit records.
- 24 local backend tests.
- Frontend TypeScript validation and production build.

Not yet certified for production:

- Hosted PostgreSQL migration and concurrency verification.
- Durable worker deployment and scaling benchmark.
- Production OIDC/MFA/token revocation.
- External telemetry and alerting.
- Backup/restore and rollback evidence.
- Penetration test and complete dependency review.
- Labeled AI evaluation benchmark.
- Authenticated live ERP, carrier, WMS or procurement integrations.

Review [Tracker.md](/D:/projects/FlowChain/Tracker.md), [FinalCheck.md](/D:/projects/FlowChain/FinalCheck.md), [V3_IMPLEMENTATION_REPORT.md](/D:/projects/FlowChain/docs/engineering/V3_IMPLEMENTATION_REPORT.md), [V3_TEST_REPORT.md](/D:/projects/FlowChain/docs/engineering/V3_TEST_REPORT.md), and [V3_KNOWN_LIMITATIONS.md](/D:/projects/FlowChain/docs/engineering/V3_KNOWN_LIMITATIONS.md) before release decisions.
