
## Cross-host RNG registry contract prepared (2026-12-06)

Added `current/v6.2/docs/RNG_CROSS_HOST_REGISTRY_CONTRACT_v944.md`. It distinguishes the tested SQLite process-shared implementation (one file, one manifest hash) from the still-undeployed cross-host service; defines namespace, atomic uniqueness, idempotency, append-only audit, fail-closed registration, no-reuse, collision policy, lifecycle, required multi-host fault tests, and named owners. The document specifies requirements; it is not evidence of a deployed registry, cross-manifest uniqueness, or independent review.


## Bootstrap and diagnostic RNG fail-closed migration (2026-12-07)

Added explicit historical-compatibility gates to nested-CV bootstrap, BMPS decision-stability and finite-horizon regret diagnostic APIs. Their default legacy seed path now fails closed. Manifest-bound paths require v9.44 shared-SQLite bindings and register finite-width fold/policy/diagnostic seed batches before downstream handoff; the regret diagnostic checks within-stream and cross-policy duplicates. Synthetic-focused suite: **32 passed, 3 warnings**, including real SQLite registry integration for all finite-width handoffs in the tested fixtures. Source-hashed evidence is in `publication/AETHER_RNG_RESAMPLING_DIAGNOSTIC_FAIL_CLOSED.md/.json`. This does not close P7: remaining launchers/callsites, transformed/historical ownership, runtime reachability, cross-host registry, global disjointness and independent review remain open. No confirmatory seeds or experiments were generated or run.


## Refreshed static launcher inventory (2026-12-07)

After the fail-closed RNG API changes, re-ran the path-corrected static AST scanner over 306 Python files and 38 experiment files. It reports 17 direct-RNG experiment sources / 51 RNG API calls and 24 seed-keyword handoff sources / 36 handoff calls; parse errors: zero. Its limited direct-launch allowlist matched zero calls, which is not proof that no entrypoints or runtime bypasses exist. Source-hashed output: `diagnostics/launcher_seed_audit_v728_after_rng_guards_20261207.json`. P7 remains open; no experiment code was launched.


## P9 source/environment delta (2026-12-07)

Preserved the prior P9 snapshot unchanged and added a source-hashed delta for the updated bootstrap/stability/regret RNG APIs, their tests, v9.44 registry, refreshed launcher scan and active v9.28 protocol. Rechecked current runtime: Windows 11, Python 3.13.6; 165 `pip freeze` lines; SHA-256 matches the 2026-12-06 environment snapshot. Focused synthetic suite: 32 passed, three warnings. P9 remains open: these are evidence hashes, not locked analysis/environment, preregistration, or independent reproduction. No execution was performed for this snapshot.


## Active-source seed-transform inventory and reconciliation (2026-12-07)

Added `tools/audit_seed_transform_lineage_v946.py` and regression tests, then scanned 307 Python files across active `src/aether_v6/`, `experiments/` and `tools/`. It catalogues 74 maximal seed-related arithmetic/XOR expressions across 45 files: 11 XOR-only, one mixed and 62 arithmetic/bitwise, zero parse errors. Filters exclude seed-set collision checks and unrelated list/count arithmetic. A hash-matched subset of the existing v7.30 source-only experiment classifications is attached; runtime is still unverified. Algebraic triage explains why fixed XOR/addition transforms do not establish independent entropy or cross-root disjointness. Detailed source/hash/formula map: `diagnostics/current_seed_transform_inventory_v946.json` and `publication/AETHER_SEED_TRANSFORM_LINEAGE_RECONCILIATION_v946.md/.json`. Combined focused validation across RNG guard/registry and transform-audit tests: **35 passed, 3 warnings**. P7 remains open pending actual owner-root mapping, effective-width/collision reconciliation, runtime reachability and independent review. No experiments or seeds were run.


## Exact seed-owner case studies (2026-12-07)

Joined transform sources to the older v9.35 literal inventory by exact SHA-256: 43/45 match; the two changed current files were excluded from old literal matching. Resolved two cases from sources and saved development results without rerunning them: (1) v6.38 and v6.40 share the same 63800000-based 24-seed cluster-bootstrap family for related analyses of the same v6.37 replay; all six overlapping depth-3 point estimates and intervals match, so classify them as shared resampling, not independent replications; (2) v6.26 uses development seeds 100–107, confirmed in its saved result. A literal 101 hit in historical G1 was only a default; both main calls pass 2026/2027 instead. Source/result assertion checks passed. These case studies resolve local ownership only; remaining transform families and global disjointness are open. See `publication/AETHER_ACTIVE_SEED_ROOT_OWNERSHIP_CROSSWALK_v946.md/.json`. No experiments or seeds were generated.


## BMPS resource grid and prerequisite update (2026-12-07)

P5 is closed for the local development power plan only. A v9.51 outcome-free profile covered the 28 arm-count/cost cells with 8 paired synthetic worlds per cell (224 pairs/448 isolated jobs); all jobs completed and no rewards were retained. Depth-2 wall medians were below BMPS in all cells, but fixed BMPS weights exclude BO training/shortlisting, so P8 remains open. P2/P3/P7/P9 remain open; owner authorization is conditional and no confirmatory seeds/runs were created. Evidence: publication/development_pilots/v951_bmps_depth2_resource_grid_r8/RESOURCE_GRID_ANALYSIS.md.


## BMPS k=4/5 exact-oracle grid (2026-12-07)

Added a deterministic 168-cell depth-2 versus exact-DP grid for four/five arms, seven costs, two fixed states/arm count, and 1–6 remaining computations. Exact action agreement was 168/168 with zero regret in this finite grid; the new regression passed. Together with the 1,640-cell two-arm lattice and 75-cell v9.27 grid, this strengthens small-horizon development validation but does not cover the h=25 domain exhaustively or provide an independent oracle. P2 remains scoped/open. No seeds generated.


## BMPS scoped gate dispositions (2026-12-07)

P2 is closed for the specified depth-2 development candidate based on deterministic exact-oracle grid checks; this is not h=25 exhaustive or optimality evidence. P3 is closed only for the “paper-aligned local BMPS” comparator after the source-to-code formula audit and explicit local-setting disclosure. Exact author-code reproduction and independent review are not claimed. P5 is closed for the local development power plan. P7/P8/P9 remain open, so owner authorization is not effective for confirmatory seeds/runs; Stage 2 remains open/unfrozen.
