# BMPS optimizer RNG migration — development proof

**Status:** implementation available for explicitly supplied synthetic development manifests; full optimizer RNG migration and launcher enforcement remain open. This is not a confirmatory manifest, protocol approval, Stage 2 freeze, or execution authorization.

## Implementation

Added `src/aether_v6/development_rng_manifest_v945.py`. Its service accepts only a fixed, caller-supplied manifest marked `development_synthetic_only`, requires the `development` stage and `confirmatory_authorization: false`, checks the canonical manifest/protocol hashes, rejects repeated root IDs or seed values, enforces declared RNG roles, and issues uniquely named deterministic child streams with spawn lineage. It does not generate root seeds.

Added an end-to-end synthetic integration test that runs the active BMPS protocol with fixed test-only roots through `ManifestRNGBindingsV944` and its file-backed SQLite uint32 registry. This exercises the optimizer proposal stream, each GP `random_state` handoff, and train/selection/test partitions under the actual binding and registry code—not a stub. The output remains `development_replication_not_confirmatory`; the audit labels every service stream synthetic and records the manifest hash.

Updated `BMPSBOVariant.seed_policy` to state both execution modes accurately. In manifest mode the optimizer's finite-width random states are issued by the optimizer root and registered before handoff. The legacy path still computes `root_seed + BO iteration`, but the core protocol now fails closed unless a caller explicitly supplies `legacy_rng_mode="historical_compatibility"`. This opt-in preserves named historical reproductions; it must not be used for new experimental launch. Manifest-bound mode rejects the legacy opt-in, and the default without either mode now fails before any RNG draw. This is a narrow core-runner guard, not launcher-wide enforcement.

## Development validation

Focused suite after the fail-closed guard: **31 passed** across the new synthetic-manifest service, active BMPS protocol, preflight descriptor, v9.44 manifest bindings and SQLite registry. There were eight warnings: one existing anyio/pytest deprecation and expected scikit-learn GP kernel-bound convergence warnings in small synthetic fixtures. No user study data, historical seed family, confirmatory manifest, or outcome comparison was read or run.

## Limits and remaining owner action

- The supplied root values are fixed toy values in tests. This is not production seed allocation and does not establish global stream disjointness.
- SHA-256 binds the supplied payload but is not a signature or independent authorization. The classification label is not a security boundary.
- SQLite uniqueness applies only to workers sharing the same database file and manifest hash with reliable SQLite locking; it is not cross-host uniqueness.
- The core BMPS runner now rejects implicit legacy RNG; callers must opt into `historical_compatibility`. Existing pipeline/adapters can still pass that option, so the full experiment-launch surface is not globally fail-closed. Map actual runtime paths, migrate approved roles, and gate historical opt-ins at the experiment boundary.
- Independent RNG lineage review remains required; P7 is open. P11 authorization and all confirmatory work remain untouched.
