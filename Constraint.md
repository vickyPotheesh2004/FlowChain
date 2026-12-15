# Flowchain — Constraints and Assumptions

## 1. Project constraints

### Environment
- Primary development environment: Windows and PowerShell.
- Python target: 3.12, invoked explicitly to avoid interpreter ambiguity.
- Node.js: use installed supported version; record exact version in README.
- GitHub is source control and CI platform.
- No mandatory Docker or Docker Desktop.
- Keep local disk usage modest; do not download large local LLMs unless explicitly approved.

### Cost
- Prefer free-tier and open-source components.
- Free tiers are subject to change; verify pricing, quotas, commercial terms and limits before adoption.
- Do not assume a service is permanently free.
- Do not incur paid usage without explicit project-owner approval.
- Add usage limits and cost visibility for model/API calls where possible.

### Product scope
- Manufacturing is the first target segment.
- Initial scenario is delayed critical material and downstream impact.
- Other domains and advanced optimization are deferred until the flagship workflow is reliable.
- The platform is an intelligence and decision-support layer, not an ERP replacement.

### Data
- Use synthetic data for initial development and demos.
- Never imply synthetic data is real customer data.
- External integration status must be one of `SIMULATED`, `SANDBOX`, `LIVE`, `UNAVAILABLE`.
- No customer or supplier confidential data without authorization.
- Store only required data and redact telemetry.

### AI behavior
- No fabricated evidence, supplier scores, costs, ETAs or confidence values.
- Unknown information must remain explicitly unknown.
- Arithmetic and policy enforcement are deterministic code.
- AI-generated content must be labeled and linked to supporting evidence.
- Retrieved documents, emails and tool outputs are untrusted input.
- LLM output must be schema-validated before use.

### Actions
- No autonomous consequential write operations.
- Require server-side authorization and explicit human approval.
- Approval must be tied to exact action payload and expire.
- Re-check policy and current external state immediately before execution.
- Record action attempts and outcomes.

## 2. Security constraints

- Secrets only in environment variables or managed secret storage.
- Never commit API keys, access tokens, database URLs or private credentials.
- Never place secrets in prompts, browser bundles, logs or test fixtures.
- Enforce tenant isolation on every read and write.
- Validate inputs and bound payload sizes.
- Use least privilege for integration credentials.
- Rate-limit public/authenticated endpoints as appropriate.
- Protect authentication cookies and CORS configuration.
- Treat MCP tools as privileged interfaces and restrict them explicitly.

## 3. Operational constraints

- API, frontend and durable workers may need separate deployment targets.
- Do not assume serverless functions can run indefinite workflows.
- Use bounded retries, timeouts, idempotency and reconciliation.
- Avoid unbounded agent loops or tool calls.
- Preserve basic deterministic exception visibility if the LLM provider is unavailable.
- Provide health checks and operational documentation.

## 4. Assumptions requiring validation

| Assumption | Validation needed |
|---|---|
| Manufacturing SMEs are a suitable first segment | User/customer interviews |
| Synthetic scenario reflects operational reality | Domain review |
| Hosted PostgreSQL free tier is sufficient | Current provider quota review |
| Hosting supports FastAPI and durable tasks | Runtime/worker test |
| OpenRouter model is suitable | Structured-output and evaluation tests |
| MCP SDK and chosen transport fit deployment | Prototype and security review |
| Flowchain name is available | Trademark/domain/repository checks |

## 5. Explicit exclusions

Unless the project owner changes this document, do not:
- introduce Kubernetes, Kafka, Redis or microservices by default;
- require Docker for local development;
- use local GPU models as a baseline;
- claim live ERP/carrier integrations without working authenticated connectors;
- use agent consensus as a substitute for evidence;
- create fake analytics or fake testimonials;
- execute purchase orders, supplier changes or stock movements without approval;
- expose tenant data through client-side filtering alone.
