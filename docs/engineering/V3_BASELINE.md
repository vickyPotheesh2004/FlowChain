# Flowchain v3 baseline

Baseline captured 2026-12-15 from the existing working tree. The repository is a Windows-compatible FastAPI/Next.js sandbox with SQLite local support and PostgreSQL-compatible SQLAlchemy models.

## Verified baseline

- Backend regression suite before this remediation: 21 tests available after the prior v2 changes.
- Frontend TypeScript validation and production build had passed before this remediation.
- Vercel project exists, but the GitHub repository link failed because the signed-in Vercel team lacks repository write/admin access.
- Vercel's generated multi-service configuration is not evidence of a durable Python worker or production database.

## Principal risks

1. Hosted PostgreSQL, backups, rollback and concurrency drills are external gates.
2. Auth0/OIDC, refresh/revocation and rate limiting are not enabled by default.
3. OpenRouter is optional and remains unavailable without a key; deterministic results must remain authoritative.
4. External ERP/carrier/WMS integrations are not live; the sandbox boundary is explicit.
5. Load, penetration and labeled AI evaluation results are not yet measured.

## Implementation sequence

Security/data integrity -> tenant-scoped retrieval -> deterministic intelligence -> bounded agent workflow -> MCP boundary -> approval execution -> frontend workflow -> evaluation and deployment verification.
