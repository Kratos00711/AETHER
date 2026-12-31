# AETHER v9.43 — Manifest RNG integration

## Scope

This release adds a manifest-bound integration layer and a paired BMPS/AETHER-candidate runner that obtains environment, potential-outcome, and policy streams from the v9.42 `ManifestBoundRNGService`. It does not generate root seeds. Service construction remains guarded by the v9.38 frozen-manifest and Stage 3 authorization checks.

## Implemented

- `src/aether_v6/rng_manifest_integration_v943.py`: role-specific bindings for optimizer, bootstrap, diagnostic, and evaluation generators; a shared 32-bit handoff collision registry per bindings instance; audit records for each legacy integer handoff.
- `src/aether_v6/bmps_paired_resource_runner_v943.py`: paired runner obtains environment and potential-outcome generators from declared roots, and obtains each BMPS/AETHER decision seed from distinct manifest-bound policy roots. The two methods share the same latent world and per-arm potential outcomes. Resource accounting preserves shared-pair CPU/wall scope and leaves unavailable RSS/GPU/native counters unknown.
- Tests use synthetic manifest fixtures and verify role adapters, runner integration, invalid-configuration fail-before-issue, and collision rejection.

## Important boundaries

- This is an integration path, not a migration of every historical RNG callsite. Existing BMPS protocol, bootstrap, diagnostic, optimizer, and evaluation implementations retain legacy entry points unless explicitly called through the v9.43 bindings/adapters. The role-specific adapter functions are available, but all production callsites have not yet been rewired.
- The uint32 registry is scoped to one `ManifestRNGBindings` instance in one process. It does not prove global uniqueness across workers, processes, or separate bindings instances.
- The BMPS and AETHER policy APIs still require integer seeds; this release records the service lineage and checks collisions at that boundary rather than removing the boundary.
- The paired runner is classified as development integration, not confirmatory evidence. It is not a Stage 3 execution authorization.
- The AETHER comparator remains the one-step EVPI-reduction candidate, not the complete THINK–PROBE–ACT framework.

## Validation

Focused command:

```bash
PYTHONPATH=src pytest -q tests/test_v943_manifest_rng_integration.py tests/test_v942_manifest_bound_rng_service.py tests/test_v941_rng_lineage_safe_runner.py
```

Result: **35 passed** across the v9.38 manifest guard, v9.40 audit, v9.41 runner, v9.42 service, v9.43 integration, and v9.21 paired-runner regression suites.. No confirmatory seeds were generated and no confirmatory experiments were run. Tests use synthetic fixture roots solely to validate the authorization and integration contract.

## Gate decision

`STAGE_2_OPEN_RNG_INTEGRATION_PARTIAL`

Stage 2 remains unfrozen. Stage 3 remains unauthorized. The active branch remains `current/v6.2`.
