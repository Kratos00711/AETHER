# AETHER v9.42 — Manifest-bound RNG service

## Scope
Adds an opt-in service that issues deterministic NumPy child generators only from roots explicitly present in an approved frozen confirmatory manifest. The service delegates gate, manifest hash, protocol hash, unused-root, uniqueness, and forbidden-seed checks to the v9.38 validator, then enforces role matching and unique `(root_id, purpose)` issuance. Supported roles: environment, potential_outcomes, policy, optimizer, bootstrap, diagnostic, evaluation, validation, and test.

## Safety boundary
The service does not generate root seeds, discover or reserve seed domains, alter historical launchers, execute experiments, or authorize Stage 3. It cannot be instantiated through `from_frozen_manifest` while the current Stage 2 gate is open. Tests use synthetic fixtures and an explicitly synthetic authorized gate solely to exercise the guard contract; no real confirmatory seeds are used or generated.

## Limitations
- This is a service primitive, not yet wired into every launcher, optimizer, bootstrap, diagnostic, or analysis callsite.
- Role-to-root assignment must be present in the frozen manifest using `rng_role`, `stream_role`, or the existing `role` field.
- It records child `SeedSequence` lineage, but does not prove cross-process/global uniqueness unless the manifest's root assignments are globally reconciled.
- NumPy generator algorithms and versions must be recorded by the eventual run manifest; this service records the PCG64 default label and software fingerprint remains an external responsibility.
- No independent review has occurred.

## Validation
Focused validation: 34 passed in 1.14s across the new service, v9.38 manifest guard, v9.37 lineage, v9.39 archive forensics, and v9.40 RNG audit suites. See `V9_42_TEST_RESULT.txt`. No confirmatory seeds were generated and no experiments were run.
