# P7–P9 single-laptop readiness report (2026-12-07)

**Chosen scope:** one designated Windows laptop, local disk only. Multi-host registry service is deferred future scope. This update records implementation and development evidence only. No confirmatory manifest, seed or comparison was generated.

## P7 — Panel RNG lineage and local registry

### Implemented and verified

- Added the canonical registry path helper `src/aether_v6/single_host_rng_registry_v952.py`, storing the per-user database at `%LOCALAPPDATA%\AETHER\RNGRegistry\handoffs.sqlite3`. It rejects missing `LOCALAPPDATA`, UNC/network volumes and unsupported platforms; it does not reset prior registrations.
- BMPS protocol manifest streams cover BO proposals (optimizer generator), GP random states (registered uint32 optimizer handoffs), training episodes, shortlist episodes and test episodes.
- Found and fixed a previously unregistered narrowing handoff: `run_bmps_multi_episode` derives a uint32 feature-Monte-Carlo seed from its episode `SeedSequence`. The active manifest-bound BMPS protocol now registers that child seed under the originating training/selection/test manifest root, with purpose including partition, episode index and feature decision, before passing it to `bmps_multi_action`. A collision fails before use.
- Manifest mode now rejects custom episode adapters unless they explicitly attest complete lineage; deterministic fixtures use that declaration. The audit record is refreshed after training/selection/test so it includes child handoffs.
- Targeted validation of manifest bindings, registry integration, BMPS development manifest integration and legacy BMPS pipeline: **21 passed**, five warnings (one existing pytest/AnyIO deprecation and small-fixture GP kernel-bound warnings).

### Still open for P7

- The reviewed active `bmps_protocol` path has development integration tests, but there is no final confirmatory panel runner that uses the canonical local registry path helper end to end. Its manifest creation must remain fail-closed and gate-guarded.
- The static source/launcher inventory still contains historical candidate callsites outside the scoped comparison. The preserved global P7 gate has not been closed on this panel-only evidence.
- Actual future panel-root lineage and exact disjointness against every relevant historical seed/derived stream cannot be finalized until a confirmatory manifest is lawfully generated after the other prerequisites close. Existing historical F914 ownership remains quarantined.
- Therefore the new code closes one identified child-seed bypass but **does not close P7**. Cross-host service is explicitly future scope.

## P8 — Laptop resource readiness

Existing resource-only evidence is retained: 28 arm-count/cost cells × 8 pairs, 448 isolated online-inference jobs; plus the 8-job reduced full-lifecycle BMPS probe covering BO/training, shortlist and test phases. Both ran on this Windows/Python machine; the latter used 120 episodes/job, horizon 8 and MC=128, far below the planned canonical budgets. It retained no rewards and used fixed development roots.

A full canonical-budget resource-only grid has now completed for all 28 BMPS arm-count/cost cells (arms 2–5 × seven costs), using one isolated lifecycle per cell: 10 BO proposals × 1,000 training episodes, 5 candidates × 5,000 validation episodes each, 2,000 test episodes, horizon 25 and MC=3,000. All 28 completed with no failures/timeouts; rewards were discarded. End-to-end wall time median was 333.55 s (range 38.97–1294.17); sampled process-tree CPU median 326.94 s; peak RSS median 153.8 MiB. Fixed development roots had zero exact overlap with the scanned literal inventory/manifests, which does not prove transformed historical disjointness.

P8 remains open: there is only one observation per cell, no repeat-based cap uncertainty, no matched depth-2 training/shortlist lifecycle or resource-quality panel, and no approved resource caps. Do not infer parity or set confirmatory caps from this one-run grid. See `publication/development_pilots/bmps_canonical_resource_grid_v953/RESOURCE_PROFILE_SUMMARY.md` and the raw JSON.

## P9 — Reproducibility readiness

The source-hashed local development bundle has been refreshed to include the canonical resource runner, schedule, progress, all 28 raw records, summary, updated code/tests and gate documents. Its inventory digest and source hashes are recorded in `publication/development_bundles/p9_development_readiness_20261207/`. The local pip-freeze/environment snapshot is still not a full OS/native dependency lock; no clean-environment reproduction or immutable prospective confirmatory input/run bundle exists. P9 remains open.

## Decision

P7 has a corrected, tested derived-feature-seed registry handoff for the active protocol. P8 and P9 have useful development evidence, not closure. Stage 2 remains open/unfrozen; confirmatory seed generation remains unauthorized; Stage 3 remains unauthorized. Do not start confirmatory comparisons until the current gate index records effective P11 after applicable gates close.
