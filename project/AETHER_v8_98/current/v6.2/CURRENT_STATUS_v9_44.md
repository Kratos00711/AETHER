# AETHER current status — v9.44

- Active development branch: `current/v6.2`.
- Latest checkpoint: v9.44, parent v9.43.
- Added a file-backed SQLite uint32 handoff registry with atomic manifest-scoped uniqueness, duplicate handoff identity rejection, and process-shared collision detection for workers using the same database file.
- Added thread-serialized manifest RNG bindings; a legacy seed is durably registered before it is returned.
- The existing v9.43 paired development runner was exercised through v9.44 bindings using synthetic fixtures.
- Focused validation: 43 passed, 0 failed across v9.44, v9.43, v9.42, v9.41, v9.21, v9.40 and v9.38 test suites.
- No confirmatory seeds were generated; no confirmatory experiments were run.
- Stage 2 remains open; Stage 3 and confirmatory seed generation remain unauthorized.
- Collision uniqueness is only established for processes sharing the same SQLite database and manifest hash on a filesystem with reliable SQLite locking. It is not a distributed multi-host guarantee.
- All-legacy-callsite migration, optimizer/bootstrap/diagnostic/transformed-seed reconciliation, launcher enforcement, and independent review remain open.
