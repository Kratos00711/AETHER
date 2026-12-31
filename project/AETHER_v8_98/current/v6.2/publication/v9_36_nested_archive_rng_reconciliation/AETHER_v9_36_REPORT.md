# AETHER v9.36 — Nested archive and RNG provenance reconciliation

## Decision

**BLOCKED.** Nested archives have been recursively inspected where readable, selected historical manifest schemas compared, and active-source RNG/seed callsites enumerated. This does **not** certify global seed-domain or stream disjointness and does not authorize Stage 3. No seeds were generated and no experiments were run.

## Archive coverage

- ZIP paths: 13
- Unique ZIP contents by SHA-256: 10
- Duplicate archive paths: 3
- Nested archive members expanded recursively: 8
- Text members with seed/RNG-related hits: 1619
- Matching lines in those members: 120950
- Active source seed/RNG callsites: 227

The machine-readable JSON records every archive path, byte size, SHA-256, duplicate relationship, matching member path/hash/line examples, manifest summary, pairwise integer intersections, and active-source callsite.

## Manifest reconciliation

Three selected current-branch manifests were schema-inspected: the v9.13 replication manifest, corrected G4 manifest, and v9.17 Track B pair-aware confirmatory manifest. The v9.17 manifest self-reports 207 integer candidates and 207 distinct integer candidates within its seed-bearing structures. This is a manifest-internal count, not independent proof that every RNG stream is disjoint. Pairwise intersections are recorded in the JSON.

## Active RNG findings

The active source tree contains explicit `SeedSequence(...).spawn(...)` child streams, `default_rng` construction from derived seeds, per-decision 32-bit seed draws, arithmetic seed derivations (for example trajectory/step and cell offsets), and default seed values in library functions. These are not interchangeable: a root seed's child streams, derived integer seeds, and independently instantiated RNGs require an end-to-end lineage map. The inventory is static and does not prove which entry points are invoked by the current candidate runner.

## Remaining blockers

1. Reproduce and independently validate the archive-scan algorithm underlying the v9.17 manifest's archived-seed disjointness claim.
2. Reconcile all seed-bearing ledgers and manifests by experimental role, including legacy Track A/Track B, BMPS development, validation, tuning, pilot, and any prospective confirmatory material.
3. Trace active runner call graphs from CLI/entry points through all seed derivations and shared RNG objects; explicitly document child-stream ownership and coupling.
4. Resolve skipped, encrypted, binary, oversized, or unsupported archive members and formats.
5. Freeze a new Stage 3 seed-domain protocol only after independent review of the above.

## Gate

- Nested archive expansion: **performed for readable ZIP members to depth five**.
- Duplicate archive copies: **identified by SHA-256**.
- Selected manifest schemas and integer intersections: **inspected**.
- Active-source RNG callsites: **enumerated statically**.
- Full seed lineage / disjointness: **not established**.
- Confirmatory seed generation: **not performed**.
- Experiment execution: **not performed**.
- Stage 3 admission: **blocked**.
