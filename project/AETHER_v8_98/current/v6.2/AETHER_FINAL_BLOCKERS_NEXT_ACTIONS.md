
## Cross-host registry contract

A contract is now specified at `current/v6.2/docs/RNG_CROSS_HOST_REGISTRY_CONTRACT_v944.md`. The deployed implementation remains file-backed SQLite scoped to a single database and manifest hash. No cross-host or cross-manifest uniqueness guarantee exists yet. RNG maintainer must deploy a transactional shared backend and complete multi-host concurrency/failure tests; project owner must define the prospective namespace/collision domain; independent reviewer must audit registry and lineage evidence. This contract does not authorize allocation.


BMPS protocol decision and development validation updated 2026-12-07; see publication/BMPS_PREREQUISITE_RESOLUTION_20261207.md. P2/P3/P8 remain open; no confirmatory seeds or runs.


## BMPS full-grid development resource profile (2026-12-07)

Ran an outcome-free resource pilot across 28 arm-count/cost cells, 8 paired synthetic worlds per cell (224 pairs, 448 isolated method jobs). All completed; order was balanced; no rewards were retained. Depth-2 had lower median end-to-end wall time in all 28 cells; overall medians: 2.184 s depth-2 / 2.490 s BMPS; CPU medians 2.141 s BMPS / 2.078 s depth-2; RSS medians 151.9 MiB BMPS / 150.9 MiB depth-2. These are local fixed-weight inference measurements only, not a quality result or canonical full-lifecycle parity: BO training/shortlist resources and approved study caps remain open. P8/P9/P7 unchanged/open; no confirmatory work. See `AETHER_v8_98/current/v6.2/publication/development_pilots/v951_bmps_depth2_resource_grid_r8/RESOURCE_GRID_ANALYSIS.md`.

## BMPS k=4/5 exact-oracle grid (2026-12-07)

Added a deterministic 168-cell depth-2 versus exact-DP grid for four/five arms, seven costs, two fixed states/arm count, and 1–6 remaining computations. Exact action agreement was 168/168 with zero regret in this finite grid; the new regression passed. Together with the 1,640-cell two-arm lattice and 75-cell v9.27 grid, this strengthens small-horizon development validation but does not cover the h=25 domain exhaustively or provide an independent oracle. P2 remains scoped/open. No seeds generated.


## BMPS scoped gate dispositions (2026-12-07)

P2 is closed for the specified depth-2 development candidate based on deterministic exact-oracle grid checks; this is not h=25 exhaustive or optimality evidence. P3 is closed only for the “paper-aligned local BMPS” comparator after the source-to-code formula audit and explicit local-setting disclosure. Exact author-code reproduction and independent review are not claimed. P5 is closed for the local development power plan. P7/P8/P9 remain open, so owner authorization is not effective for confirmatory seeds/runs; Stage 2 remains open/unfrozen.
