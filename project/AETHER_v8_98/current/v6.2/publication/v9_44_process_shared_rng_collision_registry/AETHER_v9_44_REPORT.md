# AETHER v9.44 — Process-shared RNG handoff collision registry

## Scope

v9.44 adds an opt-in SQLite-backed registry for effective uint32 seeds handed to legacy seed-taking policy APIs. It extends v9.43's per-bindings-instance collision check to independent processes that use the same manifest hash and the same SQLite database file. The v9.43 implementation and historical runners remain unchanged.

## Implemented

- `src/aether_v6/rng_handoff_registry_v944.py`: file-backed SQLite registry with a transactional `BEGIN IMMEDIATE` insert, a unique constraint on `(manifest_sha256, seed_uint32)`, and a second uniqueness constraint on `(manifest_sha256, root_id, purpose)`.
- `src/aether_v6/rng_manifest_bindings_v944.py`: thread-serialized manifest-bound stream issuance and uint32 handoff registration. A seed is registered before it is returned to the legacy API.
- Audit output reports database path, manifest-scoped handoff count, and an explicit scope label.
- Tests exercise duplicate detection across independent registry objects, a two-process concurrent collision race, separate manifest namespaces, input validation, binding audit, and the v9.43 paired development runner using v9.44 bindings.

## Concurrency and uniqueness contract

For workers using the same database file and manifest SHA-256 on a filesystem that correctly implements SQLite locking, the database enforces at most one registered occurrence of each uint32 seed in that manifest namespace. `BEGIN IMMEDIATE` and the database unique constraint provide the atomicity; this is not a best-effort in-memory pre-check.

This does **not** establish global or distributed uniqueness across:
- workers using different database files;
- hosts where the database is copied or independently mounted;
- network filesystems without reliable SQLite locking semantics;
- seeds created outside the v9.44 binding path;
- historical transformed seeds, optimizer `root_seed + iteration`, bootstrap seeds, or other legacy RNG callsites not routed through the registry.

The registry is intentionally manifest-scoped. Equal numeric uint32 values in different manifest hashes are allowed and recorded in separate namespaces. The registry does not generate root seeds and does not authorize execution.

## Validation

Focused regression command covered v9.44 registry/bindings, v9.43 integration, v9.42 service, v9.41 lineage runner, v9.21 paired runner, v9.40 RNG audit, and v9.38 manifest guard.

**Result: 43 passed, 0 failed in 7.48 seconds.**

The two-process test used two spawned worker processes contending to register the same synthetic seed into one temporary SQLite database; exactly one registration succeeded and the other was rejected. Paired-runner integration used synthetic manifest fixtures only.

No confirmatory root seeds were generated. No confirmatory experiment was run. No full repository test suite was claimed.

## Gate decision

`STAGE_2_OPEN_PROCESS_SHARED_REGISTRY_PARTIAL`

- Stage 2 remains open and unfrozen.
- Stage 3 remains unauthorized.
- Confirmatory seed generation remains unauthorized.
- Independent review remains pending.
- Complete legacy RNG callsite migration remains open.
- Global cross-host collision proof remains open.
- Optimizer, bootstrap, diagnostic, transformed-seed and historical namespace reconciliation remain open.

## Next work

1. Inventory and route all reachable active RNG callsites by role, starting with optimizer `random_state = root_seed + iteration`, BMPS protocol episode-seed partitions, bootstrap, diagnostics and transformed-seed helpers.
2. Define a durable shared registry deployment contract for multi-host execution (or a central transactional registry service) before claiming distributed uniqueness.
3. Add launcher-level manifest binding so active launchers cannot bypass the approved manifest and registry.
4. Reconcile the registry against historical and transformed-seed ledgers without generating new confirmatory roots.
5. Obtain independent review before any Stage 2 freeze or Stage 3 authorization.
