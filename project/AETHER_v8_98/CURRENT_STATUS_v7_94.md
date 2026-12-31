# AETHER Current Status — v7.94

Active development branch remains `current/v6.2`. This batch delivers v7.92, v7.93 and v7.94 together.

- v7.92: bounded transient-failure retries for GitHub acquisition requests.
- v7.93: cross-checks acquisition, ingestion, audit, build reconnaissance, preflight and admission evidence.
- v7.94: plan-only native build runner with two explicit execution acknowledgements, argv-only subprocess calls, timeout handling and fail-fast stages.

The upstream BBRL source remains unavailable. The v7.92 retry-aware live acquisition was attempted with two requests; both failed before an HTTP response because DNS resolution failed. Mocked end-to-end tests verify commit resolution, SHA-addressed archive selection, safe ingestion and manifest output. Consequently, no pinned commit, archive digest, source-tree audit, native configure/build/CTest, or parity result is claimed.

All research gates remain unchanged. Historical P0–P11 and Track A materials and prior checkpoints are retained.
