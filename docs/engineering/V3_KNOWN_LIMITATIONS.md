# Flowchain v3 known limitations

- Local JWT is the current authentication foundation; production OIDC, refresh-token rotation, revocation, MFA and rate limiting remain deployment work.
- SQLite is suitable for local/demo use only. PostgreSQL migration, backup/restore, rollback and concurrency evidence are still required.
- The sandbox MCP adapter is not an ERP, carrier or WMS integration. Live credentials and authenticated gateway identity are required.
- OpenRouter inference is optional and unavailable without `OPENROUTER_API_KEY`; deterministic investigations remain usable.
- The worker is a durable process using PostgreSQL/SQLite job leases, but deployment scaling and capacity have not been benchmarked.
- External telemetry exporters, alerting, penetration testing and labeled AI benchmark results are not yet verified.
- Vercel frontend alias returned HTTP 200 on 2026-12-15. The generated multi-service Python route returned HTTP 500 `FUNCTION_INVOCATION_FAILED`; GitHub auto-link failed due to repository permissions and the Python backend/worker still require a suitable host or a supported Vercel Python-function layout.
