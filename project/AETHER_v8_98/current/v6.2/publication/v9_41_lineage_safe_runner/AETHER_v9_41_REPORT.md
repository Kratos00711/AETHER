# AETHER v9.41 — Lineage-safe paired development runner

## Scope
This release adds an opt-in v9.41 development runner alongside the historical v9.21 runner. The historical implementation is preserved unchanged. The new runner retains `SeedSequence` root/child metadata (`entropy`, `spawn_key`, `pool_size`, child count) for the shared world, shared potential outcomes, and each policy decision stream.

## Legacy API boundary
The BMPS and AETHER-candidate policy APIs still accept integer seeds. The v9.41 runner therefore creates one `SeedSequence` child per policy decision and hands the policy a generated uint32 value. Every such handoff is registered in a single episode-wide registry shared by both methods. A duplicate numeric handoff raises immediately. The lineage record retains the parent role, spawn key and exact uint32 value.

This reduces untracked randomness and detects collisions within a paired development episode. It does **not** remove the 32-bit API limitation, establish collision-free behavior across episodes/processes, or prove global disjointness from historical transformed seeds. It is not a confirmatory launcher.

## Explicit boundaries
- Development-only paired smoke runner; no confirmatory namespace or seed generation.
- No experiment batch was run. Tests execute only small deterministic development smoke fixtures.
- No Stage 2 freeze, no Stage 3 authorization, and no independent review.
- Optimizer, bootstrap, diagnostic and other non-runner RNG paths remain separately governed by the archive-wide audit and are not claimed to be covered by this helper.
- Manifest binding and runtime reachability across all launchers remain open.

## Validation
The focused v9.41 tests exercise collision rejection, invalid uint32 values, child lineage metadata, and the paired runner's cross-method registry. The focused suite passed: 25 tests in 1.07 seconds.
