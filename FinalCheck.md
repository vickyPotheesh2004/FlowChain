# Flowchain — Final Verification Checklist

Use this checklist before calling a milestone, release or project complete. A checked box requires evidence.

## 1. Product and requirements
- [ ] Product remains focused on manufacturing supply-chain disruption intelligence.
- [ ] Flagship delayed-material scenario works end to end.
- [ ] Every implemented feature maps to a PRD requirement.
- [ ] Non-goals and limitations are documented.
- [ ] Demo/synthetic data is visibly labeled.
- [ ] No unsupported operational impact claims.

## 2. Architecture and code quality
- [ ] Frontend, API, domain logic, integrations and agent workflow have clear boundaries.
- [ ] Deterministic business logic is separate from LLM code.
- [ ] API contracts are typed and versioned.
- [ ] Errors are structured and safe.
- [ ] Configuration is environment-driven.
- [ ] No unnecessary infrastructure or dependencies.
- [ ] Windows setup instructions are tested.

## 3. Data and database
- [ ] Migrations run from an empty database.
- [ ] Constraints, foreign keys and indexes are present.
- [ ] Quantities have explicit units.
- [ ] Timestamps are UTC.
- [ ] Organization scoping is enforced.
- [ ] Tenant-isolation tests pass.
- [ ] Seed data is internally coherent and marked synthetic.
- [ ] Backups/retention/deletion limitations are documented.

## 4. AI and agent workflow
- [ ] Every factual claim references evidence or is labeled unknown.
- [ ] Facts, calculations, hypotheses and unknowns are distinguished.
- [ ] Agent outputs are schema-validated.
- [ ] No unbounded agent loops.
- [ ] Tool calls have timeouts and bounded retries.
- [ ] Prompt injection tests cover retrieved documents and tool output.
- [ ] Provider failure does not erase deterministic results.
- [ ] Model usage and evaluation limitations are documented.

## 5. Impact calculations
- [ ] Coverage formula and inventory definition are documented.
- [ ] Demand basis and time window are explicit.
- [ ] Unit consistency is validated.
- [ ] Zero/missing demand is handled safely.
- [ ] Reservations, blocked stock and safety stock are treated explicitly.
- [ ] Calculations include inputs, formula version and warnings.
- [ ] Ground-truth tests pass.

## 6. MCP and integrations
- [ ] Every tool is allowlisted and schema-validated.
- [ ] Tool execution is tenant-scoped.
- [ ] Credentials use least privilege.
- [ ] Read and write tools are separated.
- [ ] Tool outputs are treated as untrusted.
- [ ] Output sizes and timeouts are bounded.
- [ ] Integration status is visible and accurate.
- [ ] Simulated adapters are never represented as live integrations.
- [ ] Tool calls are audited with redaction.

## 7. Authorization and approvals
- [ ] Server-side RBAC protects every operation.
- [ ] UI hiding is not the only authorization mechanism.
- [ ] Write action requires authorized approval.
- [ ] Approval binds to exact payload hash.
- [ ] Expired or changed payload approval is rejected.
- [ ] Self-approval/separation-of-duties policy is enforced where configured.
- [ ] External state is rechecked before execution.
- [ ] Failure reconciliation is implemented.

## 8. UI and accessibility
- [ ] All screens in Grid.md are implemented or explicitly deferred.
- [ ] Loading, empty, partial, unauthorized and error states exist.
- [ ] Keyboard navigation works.
- [ ] Focus indicators are visible.
- [ ] Status is not conveyed by color alone.
- [ ] Contrast is checked.
- [ ] Tables are responsive and accessible.
- [ ] Approval dialog summarizes exact action.
- [ ] Demo/sandbox label is persistent.

## 9. Testing and evaluation
- [ ] Unit tests pass.
- [ ] Integration tests pass.
- [ ] API contract tests pass.
- [ ] Workflow tests pass.
- [ ] Security and tenant-isolation tests pass.
- [ ] Frontend critical-flow tests pass.
- [ ] Evaluation dataset and labels are versioned.
- [ ] Metrics are computed reproducibly.
- [ ] Benchmark claims match actual recorded results.

## 10. Deployment and operations
- [ ] CI passes from a clean checkout.
- [ ] Secrets are not present in repository or frontend bundle.
- [ ] CORS/auth/HTTPS settings are reviewed.
- [ ] Migrations are applied safely.
- [ ] Health/readiness checks work.
- [ ] Worker runtime limitations are documented.
- [ ] Logs and traces redact sensitive data.
- [ ] Backup/restore and rollback notes exist.
- [ ] Free-tier quota and cost assumptions are documented.

## 11. Release decision

**Release status:** `NOT_READY` until every critical item is evidenced.

## Latest verification record

**Verification date:** 2026-12-15

Verified locally:
- Backend test suite: 21 passed (`PYTHONPATH=backend pytest -q`).
- Clean Alembic migration: passed.
- Python compilation: passed.
- Frontend TypeScript validation: passed.
- Next.js production build: passed.
- API health and metrics endpoints: HTTP 200.
- Frontend development server smoke test: HTTP 200.
- Worker startup and graceful `Ctrl+C` shutdown: passed.
- P0 remediation tests: bearer-only protected routes, forged-header rejection, changed approval-payload rejection, worker graph execution, and sandbox action execution controls passed.
- V3 remediation tests: tenant-scoped retrieval, persisted deterministic impact/recovery records, database MCP boundary, and expired-lease recovery are covered by the passing regression suite.
- Vercel smoke: frontend alias HTTP 200; configured backend health route HTTP 500 `FUNCTION_INVOCATION_FAILED` (deployment blocked, not a pass).

Still required before release status can change:
- Hosted PostgreSQL migration and concurrency verification.
- Production backend/frontend deployment and domain smoke test.
- Backup/restore and rollback evidence.
- Load test with recorded p50/p95/p99 latency and capacity limits.
- External telemetry backend, alerting, and incident runbook.
- Penetration testing and dependency vulnerability review.
- Authenticated live integration contracts and end-to-end verification.
- Labeled AI evaluation benchmark with reproducible results.

Record:
- Commit:
- Build:
- Test report:
- Deployment:
- Known limitations:
- Approver:
- Date:

Do not use a checklist completion claim without attached evidence.
