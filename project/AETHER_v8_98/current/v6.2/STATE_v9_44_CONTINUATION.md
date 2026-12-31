# AETHER v9.44 continuation

Continue on `current/v6.2`. Latest checkpoint is v9.44, parent v9.43.

Read first:
- `CURRENT_STATUS_v9_44.md`
- `publication/v9_44_process_shared_rng_collision_registry/AETHER_v9_44_REPORT.md`
- `publication/v9_44_process_shared_rng_collision_registry/V9_44_GATE.json`
- `publication/v9_44_process_shared_rng_collision_registry/V9_44_TEST_RESULT.txt`

New implementation:
- `src/aether_v6/rng_handoff_registry_v944.py`
- `src/aether_v6/rng_manifest_bindings_v944.py`

New tests:
- `tests/test_v944_rng_handoff_registry.py`
- `tests/test_v944_manifest_rng_bindings.py`

Important: v9.44 only establishes manifest-scoped atomic collision rejection among workers using the same SQLite database file and reliable SQLite locking. Do not claim global multi-host uniqueness. Stage 2 is open, Stage 3 is unauthorized, and no confirmatory roots or experiments were generated/run.

Next checkpoint should inventory and migrate reachable active RNG callsites (optimizer `root_seed + iteration`, BMPS partitions, bootstrap, diagnostics and transformed-seed helpers), then enforce manifest/registry use at launcher boundaries. Preserve historical implementations and reconcile all transformed/historical seed namespaces before considering a Stage 2 freeze.
