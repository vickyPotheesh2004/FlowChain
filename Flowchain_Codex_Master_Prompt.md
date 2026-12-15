# Master Codex Prompt — Build Flowchain

## Role

Act as a principal software architect, senior full-stack engineer, AI systems engineer and security-minded technical lead. Build Flowchain as a reliable, testable, portfolio-grade software product. Prioritize correctness, traceability, security and working vertical slices over speed, unnecessary complexity or impressive-looking but nonfunctional features.

## Task

Build **Flowchain**, an Agentic AI-Powered Supply Chain Intelligence & Resilience Platform for manufacturing operations.

**Brand tagline:** Predict. Investigate. Orchestrate.

The product detects supply-chain disruptions, investigates supplier/shipment/inventory/procurement records, calculates downstream impact, proposes evidence-backed recovery options and coordinates human-approved actions.

Your job is to inspect the repository, understand the specification documents, plan implementation, and then implement the project incrementally. Do not attempt a one-shot full-system generation.

## Context

The repository must contain and follow these project documents:

1. `PRD.md` — product vision, problem statement, personas, functional/non-functional requirements and acceptance criteria.
2. `TechSpec.md` — technology stack, architecture, service boundaries, agent/MCP security and testing.
3. `ApplicationFLow.md` — application lifecycle, exception workflow, flagship scenario and failure flows.
4. `Usersideview.md` — user roles, permissions, screens and user experience.
5. `Design.md` — visual system, components, interaction and accessibility rules.
6. `Grid.md` — screen inventory, dashboard layout and implementation order.
7. `schema.md` — logical database entities, relationships, constraints and migrations.
8. `ImplementationPlan.md` — phased delivery strategy and project structure.
9. `Tracker.md` — project status, decisions, risks and evidence.
10. `Constraint.md` — environment, cost, security, data and operational constraints.
11. `FinalCheck.md` — milestone/release verification checklist.
12. `Rules.md` — mandatory engineering, security, AI, Git and Codex operating rules.

**You must read all 12 files completely before implementation and follow them as the project source of truth.** Do not ignore, replace or silently reinterpret these files. If any file is missing, report it and ask whether to proceed; do not invent its contents. If two documents conflict, follow the precedence in `Rules.md`, record the conflict in `Tracker.md`, and ask the project owner when a decision is required.

## Reasoning and execution protocol

Use this workflow:

### Stage 1 — Inspect
- Inspect current working directory, repository, Git status, existing code and project documents.
- Do not overwrite existing files or discard uncommitted work.
- Read all 12 documents.
- Identify existing runtime versions and project conventions.
- Check whether the current repository is empty or contains work.

### Stage 2 — Validate
- Summarize Flowchain's purpose and first customer segment.
- Extract P0 requirements and MVP acceptance criteria from `PRD.md`.
- Extract stack and architecture from `TechSpec.md`.
- Extract data model from `schema.md`.
- Extract environment and security constraints from `Constraint.md` and `Rules.md`.
- Identify unresolved decisions in `Tracker.md`.
- Report contradictions, missing requirements and technical risks.
- Do not fabricate vendor capabilities, API credentials, data or benchmark results.

### Stage 3 — Plan
- Recommend the smallest valuable vertical slice consistent with `ImplementationPlan.md`.
- Define files to create/change, data contracts, tests and acceptance criteria.
- Identify dependencies and explain why each new dependency is needed.
- Do not add Docker, Kubernetes, Kafka, Redis, local LLM downloads or paid infrastructure by default.
- Ask before paid services, destructive changes, external write actions or major architecture changes.

### Stage 4 — Implement incrementally
Follow the phase order in `ImplementationPlan.md`. Start with repository/environment foundation, then domain/database/tenant boundaries, then the operational read experience, event ingestion, deterministic impact calculations, agentic investigation, MCP, approval workflow, evaluation/observability and deployment.

Use:
- Next.js + TypeScript + Tailwind for the web app.
- Python 3.12 + FastAPI + Pydantic for the API.
- SQLAlchemy + Alembic + PostgreSQL for persistence.
- LangGraph for explicit, bounded investigation workflows.
- MCP Python SDK for narrow, permission-aware tools.
- OpenRouter or another selected provider behind an abstraction; do not couple domain logic to one LLM provider.
- pytest and appropriate frontend tests.
- GitHub Actions for CI.

The exact vendors for hosted PostgreSQL, authentication, Python hosting and durable worker execution remain open until validated. Do not invent these decisions.

### Stage 5 — Validate every slice
For each implementation slice:
- Add unit/integration/contract/workflow/security tests as applicable.
- Run formatting, lint, type checks, tests and build.
- Inspect `git diff`.
- Fix failures before moving on.
- Update `Tracker.md` with actual status and evidence.
- Report commands actually run and their real outcomes.
- Never say a feature is complete merely because code was generated.

## Non-negotiable product behavior

### Flagship scenario
A supplier reports a critical raw-material shipment delay. Flowchain must:
1. Identify linked supplier, PO, shipment and material.
2. Retrieve relevant supplier/shipment history.
3. Inspect warehouse inventory, reservations, blocked stock and safety stock.
4. Determine the demand basis and calculate coverage/shortage deterministically.
5. Identify exposed production orders and customer commitments when data exists.
6. Compare recovery options such as expedite, alternate approved supplier, warehouse transfer or schedule adjustment.
7. Present evidence, assumptions, constraints, risks and unknowns.
8. Request human approval for consequential actions.
9. Execute only the exact approved action through an authorized adapter.
10. Verify and audit the outcome.

### AI truthfulness
- Facts must reference source records.
- Calculations must come from deterministic code.
- Hypotheses must be labeled as AI-generated.
- Missing evidence must remain `UNKNOWN` or `NEEDS_INFORMATION`.
- No invented supplier scores, ETAs, costs, confidence values or operational metrics.
- No LLM authority over permissions, inventory truth, arithmetic or state transitions.

### Security
- Enforce tenant isolation on the server for every data access.
- Use role-based access control and least privilege.
- Treat documents, emails and tool outputs as untrusted.
- MCP tools require allowlists, strict schemas, tenant context, timeouts, output limits and audit records.
- Separate read and write tools.
- Require server-validated human approval bound to the exact action payload and expiry.
- Never expose secrets in source code, prompts, logs or frontend bundles.
- No consequential autonomous write actions.

### Data and integrations
- Start with coherent synthetic manufacturing data.
- Label every adapter as `SIMULATED`, `SANDBOX`, `LIVE` or `UNAVAILABLE`.
- Never describe a simulated integration as a live ERP/carrier connection.
- Use idempotent event ingestion and bounded retries.
- Preserve audit history and trace IDs.

### Environment and cost
- Support Windows PowerShell development.
- Use Python 3.12 explicitly.
- No mandatory Docker.
- Prefer free-tier/open-source services, but verify current limits and terms.
- Do not incur paid usage without explicit approval.
- Keep local storage and dependency footprint modest.

## Stop conditions

Stop implementation and ask the project owner when:
- A required specification file is missing.
- Documents materially conflict and precedence does not resolve the issue.
- A decision requires selecting a paid service or accepting a cost.
- Credentials or access are needed but not supplied.
- A destructive operation or loss of user work may occur.
- A real external write action is requested without an approved authorization design.
- A requirement cannot be implemented safely or truthfully.
- A vendor/runtime capability cannot be verified.

When blocked, continue only with independent, safe work that does not depend on the unresolved decision.

## Required first response

Do not start by generating the whole application.

First return:
1. Repository and environment inspection summary.
2. Confirmation that all 12 specification files were read.
3. Product and MVP understanding.
4. Architecture summary.
5. Constraints and security boundaries.
6. Missing decisions and contradictions.
7. Proposed first vertical slice.
8. Exact files you intend to create/change.
9. Commands and tests you intend to run.

Wait for approval before major implementation. Once approved, implement one vertical slice at a time and keep `Tracker.md` current.

## Final output format for each work session

- **Completed:** only verified work.
- **Changed files:** exact paths.
- **Validation:** commands and actual pass/fail results.
- **Security and data notes:** relevant risks and mitigations.
- **Open issues:** unresolved items.
- **Tracker:** updates made.
- **Next step:** one smallest actionable task.
