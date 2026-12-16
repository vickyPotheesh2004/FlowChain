# Flowchain AI

**Predict. Investigate. Orchestrate.**

Flowchain AI is an evidence-first supply-chain intelligence platform for manufacturing operations. It receives disruption events, correlates supplier, purchase-order, shipment, inventory and production records, calculates impact deterministically, and coordinates human-approved recovery actions.

This repository contains a working sandbox/demo system. Synthetic records are explicitly labelled. Live ERP, WMS, carrier, supplier and procurement integrations are not claimed until authenticated connectors are configured and verified.

## System architecture

```mermaid
flowchart LR
  USER[Operations user] --> WEB[Next.js frontend]
  WEB --> API[FastAPI API over HTTPS]
  API --> AUTH[JWT/RBAC and tenant isolation]
  API --> DOMAIN[Domain services]
  DOMAIN --> DB[(PostgreSQL production<br/>SQLite local/demo)]
  DOMAIN --> IMPACT[Deterministic impact engine]
  DOMAIN --> JOBS[(Workflow job table)]
  JOBS --> WORKER[Durable Python worker]
  WORKER --> GRAPH[Bounded LangGraph workflow]
  GRAPH --> MCP[Allowlisted MCP boundary]
  MCP -. sandbox .-> SYSTEMS[ERP/carrier/WMS adapters]
  GRAPH -. optional .-> LLM[OpenRouter provider]
  API --> OBS[Trace IDs, JSON logs, metrics]
```

### Design guarantees

- Arithmetic, validation, authorization and state transitions are deterministic application code.
- LLM output is optional and never authoritative for quantities, permissions, costs or ETAs.
- Organization-owned queries are tenant-scoped server-side.
- Consequential actions require approval bound to an exact payload hash.
- MCP tools are allowlisted and separated into read and approval-gated sandbox paths.
- Data status is visible as `SYNTHETIC`, `MANUAL`, `SANDBOX`, `LIVE` or `UNAVAILABLE`.

## Repository layout

```text
backend/app/        FastAPI API, domain models, services, agents, MCP, worker
backend/migrations/ Alembic migrations
backend/tests/      pytest API, security, domain and workflow tests
frontend/app/       Next.js pages and operational dashboard
frontend/lib/       Runtime API/WebSocket URL resolution
docs/engineering/   V3 reports and known limitations
*.md                Product, architecture, schema and governance specifications
```

## Requirements

- Python 3.12.
- Node.js 20+ and npm.
- PostgreSQL for production; SQLite for local/demo use.
- Docker is not required.

## Local setup — Windows PowerShell

From `D:\projects\FlowChain`:

```powershell
Copy-Item .env.example .env
py -3.12 -m venv backend\.venv
.\backend\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".\backend[test]"
```

Start the API in terminal 1:

```powershell
Set-Location D:\projects\FlowChain
.\backend\.venv\Scripts\Activate.ps1
$env:PYTHONPATH = "backend"
python -m uvicorn app.main:app --app-dir backend --port 8000
```

Start the frontend in terminal 2:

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

The local seed creates 16 coherent exception records with stable references such as `DEMO-EX-001`, related suppliers/materials/shipments, and explicit synthetic classification. The dashboard supports live refresh, search, and manual database entry.

## API and dashboard capabilities

```text
GET  /health
GET  /metrics
POST /api/v1/auth/login
GET  /api/v1/dashboard?q=...
GET  /api/v1/dashboard/stream?token=...
POST /api/v1/manual-data
POST /api/v1/events
POST /api/v1/impact
POST /api/v1/exceptions/{id}/investigate
GET  /api/v1/exceptions/{id}/recovery-options
POST /api/v1/recommendations/{id}/approval
POST /api/v1/approvals/{id}/decision
POST /api/v1/approvals/{id}/execute
```

Manual dashboard data is persisted to event, exception, evidence and audit tables. Duplicate manual source IDs are idempotent.

## Environment configuration

Local `.env`:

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
```

Production must use managed PostgreSQL, a random JWT secret, HTTPS-only CORS origins and a secret manager. Set `ENVIRONMENT=LIVE` only after real integrations and security controls are verified.

## Database and migrations

```powershell
Set-Location D:\projects\FlowChain
.\backend\.venv\Scripts\Activate.ps1
Set-Location backend
$env:PYTHONPATH = "."
alembic upgrade head
```

Use Alembic for production schema changes. The startup seed is intended for local/demo environments; production data should be loaded through controlled migrations or authenticated ingestion.

## Worker

Run the worker as a separate durable process:

```powershell
Set-Location D:\projects\FlowChain
.\backend\.venv\Scripts\Activate.ps1
$env:PYTHONPATH = "backend"
python -m app.workers.runner
```

Do not deploy the worker as a short-lived serverless function. The queue uses database-backed leases and can requeue expired work.

## Verification before release

```powershell
Set-Location D:\projects\FlowChain
.\backend\.venv\Scripts\python.exe -m pytest -q backend\tests
.\backend\.venv\Scripts\python.exe -m compileall -q backend\app
Set-Location backend
..\backend\.venv\Scripts\python.exe -m alembic upgrade head
Set-Location ..\frontend
npx tsc --noEmit
npm run build
```

Do not report deployment success without health, login, dashboard, WebSocket and approval smoke tests against deployed URLs.

## Production deployment shape

Use three separately managed workloads:

1. Next.js frontend on Vercel or another Next.js host.
2. FastAPI API on a Python-capable long-running host.
3. Durable worker on a Python-capable process host.

Use managed PostgreSQL as the production source of truth. Configure backups, restore testing, migrations, logs, metrics, alerts and rollback before accepting real users.

### Redeploy the frontend to Vercel

Deploy the `frontend` directory. Do not use the root multi-service configuration for the Python API; the previous generated backend service returned `FUNCTION_INVOCATION_FAILED`.

```powershell
Set-Location D:\projects\FlowChain\frontend
npm ci
npm run build
npm install --global vercel@latest
vercel login
vercel link
vercel env add NEXT_PUBLIC_API_URL --environment production
```

When prompted for `NEXT_PUBLIC_API_URL`, enter the public HTTPS URL of the separately deployed FastAPI API, such as `https://flowchain-api.example.com`.

Deploy:

```powershell
vercel --prod
```

For subsequent redeployments:

```powershell
Set-Location D:\projects\FlowChain\frontend
vercel --prod
```

After deployment, verify that browser requests target the configured API URL rather than `localhost`.

### Deploy the FastAPI API

Use a Python-capable host that supports environment variables, HTTPS, persistent PostgreSQL connections and a long-running web process.

```text
Working directory: backend
Build command: python -m pip install .
Start command: uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

Set API environment variables:

```env
DATABASE_URL=postgresql+psycopg://user:password@host/database?sslmode=require
ENVIRONMENT=SANDBOX
JWT_SECRET=<long-random-secret>
CORS_ORIGINS=https://<your-vercel-domain>
OPENROUTER_API_KEY=<optional>
OPENROUTER_MODEL=openai/gpt-4o-mini
```

Run migrations as a release step:

```powershell
python -m alembic upgrade head
```

Verify:

```powershell
Invoke-RestMethod https://<api-domain>/health
```

### Deploy the worker

Create a separate worker process using the same backend revision and environment:

```text
Working directory: backend
Start command: python -m app.workers.runner
```

Keep API and worker on the same database. Verify queue depth, lease recovery and graceful restart behavior.

### Connect frontend and API

The Vercel variable must contain only the API origin, without `/api/v1`:

```text
NEXT_PUBLIC_API_URL=https://<api-domain>
```

The API CORS setting must contain the exact frontend origin:

```text
CORS_ORIGINS=https://<vercel-domain>
```

Redeploy the frontend after changing `NEXT_PUBLIC_API_URL`; public Next.js variables are embedded at build time.

## Deployment smoke test

```powershell
$api = "https://<api-domain>"
$frontend = "https://<vercel-domain>"
Invoke-RestMethod "$api/health"
$login = Invoke-RestMethod -Uri "$api/api/v1/auth/login" -Method Post -ContentType "application/json" -Body '{"email":"admin@example.test","password":"DemoPassword!123"}'
$headers = @{ Authorization = "Bearer $($login.access_token)" }
Invoke-RestMethod "$api/api/v1/dashboard" -Headers $headers
Invoke-WebRequest $frontend -UseBasicParsing
```

Do not use demo credentials for real users. Replace local JWT login with production OIDC, refresh/revocation, MFA, rate limiting and security monitoring before production release.

## External data sources

Kaggle datasets are normally historical snapshots and are not inherently real-time. A live carrier, ERP, WMS or procurement adapter must provide authenticated polling/webhooks, schema validation, idempotency, tenant authorization, timeouts and audit records before its data is labelled `LIVE`.

## Security and operations checklist

- Keep `.env`, database files, virtual environments and `.next` out of releases.
- Use a secret manager; never put API keys in source or browser code.
- Restrict CORS to the deployed frontend origin.
- Run dependency audits, Bandit, API/security tests and penetration testing.
- Run PostgreSQL backup/restore and rollback drills.
- Measure p50/p95/p99 latency, concurrent users, queue throughput and worker recovery.
- Configure external logs, traces, metrics, alerts and retention.
- Review [FinalCheck.md](/D:/projects/FlowChain/FinalCheck.md) and [Tracker.md](/D:/projects/FlowChain/Tracker.md) before release.

## Current release status

The codebase is a verified sandbox/MVP foundation with local API, worker, database-backed dashboard, deterministic impact engine, bounded workflow, MCP boundary, approval controls and frontend build. It is **not yet certified production-ready** until hosted PostgreSQL, API/worker deployment, backups, rollback, load testing, external telemetry, production authentication, live integrations and security evaluation are independently verified.
