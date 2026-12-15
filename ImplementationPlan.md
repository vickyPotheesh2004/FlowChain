# Flowchain — Implementation Plan

## 1. Delivery strategy

Build Flowchain as a sequence of working vertical slices. Do not create all agents, integrations or dashboards before the underlying data model, authorization and deterministic workflows exist.

**Development constraints:** Windows + PowerShell, Python 3.12, Node.js, GitHub, free-tier-first, no mandatory Docker. Keep dependencies and local storage controlled.

## 2. Phase 0 — Repository and environment

- Create repository and branch strategy.
- Confirm GitHub account and Git identity.
- Create `backend/`, `frontend/`, `docs/`, `scripts/`, `.github/workflows/`.
- Create Python 3.12 virtual environment explicitly.
- Add `.env.example`; never commit `.env`.
- Add README, license decision, `.gitignore`, editor config.
- Add lint/type/test commands and CI skeleton.

**Exit:** clean install instructions work on Windows; CI runs on an initial commit.

## 3. Phase 1 — Domain foundation

- Define domain enums and Pydantic schemas.
- Implement PostgreSQL connection and SQLAlchemy models.
- Add Alembic and initial migration.
- Seed a small, coherent manufacturing demo dataset.
- Implement organization scoping and authorization dependencies.
- Add unit and repository tests.

**Exit:** data model migrates, seed data loads, tenant isolation tests pass.

## 4. Phase 2 — Operational read experience

- Build app shell, authentication integration and role-aware navigation.
- Implement dashboard, exceptions list/detail, supplier, shipment and inventory views.
- Add API pagination, filtering and stable response contracts.
- Add loading, empty, partial and error states.
- Mark all seed data as demo/synthetic.

**Exit:** user can inspect the connected flagship scenario without AI.

## 5. Phase 3 — Event ingestion and exception detection

- Implement canonical event envelope.
- Add event validation, idempotency and source classification.
- Implement deterministic rules for shipment delay, PO mismatch and inventory risk.
- Add exception lifecycle state machine.
- Add event timeline and audit events.

**Exit:** repeat event ingestion creates no duplicate side effects; rule tests pass.

## 6. Phase 4 — Deterministic impact analysis

- Implement usable inventory and demand basis.
- Implement coverage and shortage calculations.
- Link material to PO, shipment, warehouse and production order.
- Return inputs, units, formula version, result and warnings.
- Test edge cases: zero demand, missing demand, negative/invalid quantities, unit mismatch, stale data and partial reservations.

**Exit:** calculations match ground truth; LLM is not used for arithmetic.

## 7. Phase 5 — Agentic investigation

- Define typed LangGraph state.
- Implement monitoring, supplier, logistics, inventory, resolution and governance nodes.
- Add evidence retrieval interfaces.
- Add bounded retries, timeout, checkpoint and resume behavior.
- Use provider abstraction for LLM.
- Require structured outputs and evidence references.
- Add prompt-injection test cases for supplier notes and retrieved content.

**Exit:** flagship scenario produces structured findings with facts/calculations/hypotheses/unknowns clearly separated.

## 8. Phase 6 — MCP and integration adapters

- Define adapter interfaces before choosing vendors.
- Implement simulated ERP, inventory and shipment adapters.
- Expose narrow read-only MCP tools first.
- Add tool allowlist, schema validation, tenant context, output limits and audit.
- Add write tools only after approval architecture is tested.
- Clearly label simulated/sandbox/live adapters.

**Exit:** MCP tools cannot cross tenant boundaries or bypass policy; integration status is visible.

## 9. Phase 7 — Recommendations and approval

- Generate candidate options from constrained templates/rules.
- Use LLM for explanation and comparison, not feasibility authority.
- Implement policy checks and approval workflow.
- Bind approval to immutable action payload hash and expiry.
- Execute only after server validation.
- Reconcile external state after failures.

**Exit:** unauthorized or modified action cannot execute; approval tests pass.

## 10. Phase 8 — Evaluation and observability

- Create 50–100 labeled synthetic scenarios.
- Add deterministic ground-truth calculations.
- Evaluate exception detection, evidence coverage, investigation fields and policy compliance.
- Add pytest and optional DeepEval checks.
- Instrument API, graph nodes and tool calls with trace IDs.
- Redact sensitive data.
- Publish benchmark methodology and actual results only.

**Exit:** reproducible evaluation command and honest benchmark report exist.

## 11. Phase 9 — Deployment and hardening

- Choose hosted PostgreSQL and Python hosting after quota/runtime review.
- Deploy frontend and API separately as appropriate.
- Configure secrets securely.
- Run migrations as controlled release step.
- Add health/readiness checks and backup/restore notes.
- Verify CORS, cookies, HTTPS, auth callbacks, tenant isolation and rate limits.
- Document worker limitations and retry behavior.
- Run end-to-end smoke tests.

**Exit:** deployed demo works; no unsupported production claims.

## 12. Suggested initial project structure

```text
flowchain/
  backend/
    app/
      api/
      agents/
      core/
      domain/
      integrations/
      mcp/
      repositories/
      schemas/
      services/
      evaluation/
    migrations/
    tests/
    pyproject.toml
  frontend/
    src/
      app/
      components/
      features/
      lib/
      types/
    package.json
  docs/
    PRD.md
    TechSpec.md
    ApplicationFLow.md
    Usersideview.md
    Design.md
    Grid.md
    schema.md
    ImplementationPlan.md
    Tracker.md
    Constraint.md
    FinalCheck.md
    Rules.md
  scripts/
  .github/workflows/
  .env.example
  .gitignore
  README.md
```

## 13. Delivery rules

- Implement one vertical slice at a time.
- Before adding a dependency, justify it and check maintenance/runtime/cost.
- Keep local setup reproducible.
- Do not add Docker unless explicitly approved.
- Do not build mock buttons that claim to perform real operations.
- Do not claim a feature is complete until tests and acceptance criteria pass.
- Update `Tracker.md` after every meaningful task.
