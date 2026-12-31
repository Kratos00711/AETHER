# AETHER consolidated continuation changelog

This is a single consolidated package of the supplied v9.44 master plus local, additive continuation work. No new numbered checkpoint was created. Existing v9.45/v9.46 files remain included as history.

## Local implementation changes

- Added opt-in manifest-bound RNG support in BMPS paper-protocol development execution for proposal, GP optimizer, and train/selection/test streams; added collision checks and lineage output. Legacy mode remains for compatibility and is not an approved confirmatory path.
- Added opt-in manifest-bound bootstrap/evaluation streams to the paired nested-CV bootstrap.
- Added opt-in manifest-bound diagnostic streams to BMPS decision stability and exact-versus-one-step candidate gap diagnostics.
- Added a v9.44 manifest service/registry integration fixture for BMPS protocol and rcomp development paths.
- Added posterior-expected and latent-world dual terminal reward metrics to the manifest-bound paired development runner.
- Hardened seed-inventory scanning for Windows encoding/path handling and archive folders ending in `.zip`; added regression coverage.

## Evidence and reports

- Expanded 27 discovered nested ZIP occurrences representing 10 unique contents (about 169 MB uncompressed); integrity checked each unique archive.
- Added archive-wide seed literal/API candidate inventory and duplicate-literal review; explicitly not a disjointness proof.
- Added framework claim-to-code review and development-only paired-power sensitivity scenarios.
- Added local development environment snapshot and file-level SHA-256 manifest.
- Tests: latest focused current-branch cross-area suite 230 passed, 1 skipped; frozen Track B v4 tests 16 passed. Full suite attempt: 1,511 passed, 15 skipped, 44 failed before installing missing `mpmath` and `cloudpickle`; targeted suites after installation passed, but full suite was not rerun. See the completion ledger for platforms/dependency/hash-bound details.

No confirmatory seeds or experiments were run. Stage 2 remains open and unfrozen; Stage 3 and confirmatory execution are not authorized in the recorded project gates. Independent reviews and P11 authorization remain outstanding.

- Added a line-coverage runtime-test reachability report: 206 passed, 1 skipped. It records execution of migrated RNG call statements in development tests and explicitly leaves real experiment launcher/runtime reachability open.

- Installed missing test dependencies and reran the broad current-branch suite: 1,533 passed, 15 skipped, 23 failed. Categorized residual Windows/platform and frozen hash-bound fixture failures in the completion ledger; raw output preserved.

- Fixed a Windows path-classification bug in the launcher scanner and added regression tests. The corrected scan found 17 RNG-bearing experiment sources / 51 API callsites / 26 seed transforms among 38 experiment files. Corrected inventory and exact callsite report added; real runtime reachability remains open.

- Ran the broad suite under coverage: 1,535 passed, 15 skipped, 23 failed. Mapped test-exercised RNG lines to the corrected source inventory; 11/51 experiment RNG callsites across 6 files were exercised. Explicitly limited this to test reachability, not real launcher safety.

- Added deterministic depth-2 BMPS exact-DP calibration across 1,640 synthetic cells. Documented action agreement, exact tie set, truncation regret and remaining P2 limitations; no seed or experiment used.

- Added source-hashed Stage 2 closure dossier and machine-readable P1–P11 evidence index. Recorded latest checkpoint v9.46 separately from controlling gate v9.44; Stage 2 remains open.

- Reviewed the primary UAI BMPS paper and supplement; added source-to-protocol reconciliation clarifying which task/cost/budget details are explicit versus figure-reconstructed or ambiguous. Updated P1 dossier and evidence index; gate remains open pending owner and independent review.

- Extended the v9.44 SQLite registry with atomic batch registration and wired all finite-width seed handoffs in BMPS manifest mode through it before return, including GP optimizer and train/selection/test episode seeds. Added rollback, duplicate, lineage, and integration-count tests; focused validation: 21 passed. This is partial migration evidence only; P7 and P10 remain open.


## Supplied v9.14 archive reconciliation (2026-12-06)

Inspected `D:\Research Paper\AETHER\Versions\files.zip` read-only. Outer and both nested ZIP CRC checks passed; the v9.14 report's declared nested-archive SHA-256 prefixes match; 200 slim-package and 23 workspace-patch checksums passed. No bundled script was executed. See `AETHER_v9_14_FILES_ZIP_RECONCILIATION.md` for the branch crosswalk and caveats.

The v9.14 archive contains useful exact Track B parity-chain allocation/stopping grids and an RNG source review, but its report says its protocol followed earlier results and was not blind or independent. It explicitly excludes faithful BMPS/Dynamic VOC comparisons; its F914 scan checks only selected text formats and literal widths. Keep it as candidate evidence pending formula/source/seed-lineage reconciliation. Do not rerun its bundled reproduction script or count it as the planned current Stage 2 comparison.

Evidence-scope clarification: the current v6.2 continuation has generated no new confirmatory seeds or experiments, but preserved Track B v4 historical/frozen materials and the v7.15 publication-path memo describe an earlier Track B v4 confirmatory run. Reports must distinguish that historical evidence from the still-open v9.44 Stage 2 gate; avoid saying that no confirmatory outcomes exist anywhere in project history.

- Reconciled the supplied v9.14 files.zip read-only; added a source-hashed candidate-evidence crosswalk and corrected confirmatory-history scope. No bundled seeds or experiments were rerun; no Stage 2 gate was promoted.



### v9.14 supplemental source preservation

Copied the user-provided `files.zip` byte-for-byte into `current/v6.2/publication/supplemental_v914_candidate_evidence/`, verified the SHA-256 against the source, and safely expanded both nested ZIPs (236 and 30 entries) after path/symlink and CRC checks. This is a segregated candidate-evidence lane; no scripts were executed and no active or frozen source was overlaid.


## P9 development reproducibility snapshot (2026-12-07)

Created `AETHER_P9_DEVELOPMENT_REPRODUCIBILITY_SNAPSHOT.json/.md`, hashing 21 active BMPS/protocol/RNG/test and historical Track B source, manifest and result artifacts, the current Windows/Python environment's pip-freeze fingerprint, and the prior development environment snapshot. All listed artifact hashes were verified. The snapshot records the environment mismatch with the historical Linux/Python 3.13.5 Track B run and lists the missing comparator/config/inputs/run manifest. P9 remains open; no execution, preregistration, freeze, or authorization is claimed.

## P8 development resource harness (2026-12-07)

Added `resource_parity_panel_v945.py` with three synthetic tests (3 passed). Each method is run separately through the existing spawn-isolated sampler; failure/timeout status is retained and any incomplete roster is ineligible. The helper is outcome-blind. No canonical BMPS/Track B comparisons were run; P8 remains open pending approved inputs/caps, actual repeated/order-balanced resource records, and independent review.

Follow-on regression check: the new panel, existing isolated-comparator tests, and resource-accounting tests passed together (**44 passed**). One existing anyio/pytest plugin deprecation warning remains; it does not affect these results.

## v9.14 Track B formula reconciliation (2026-12-07)

Added a source-hashed crosswalk and two synthetic exact tests comparing v9.14 parity-chain formulas to active corrected/frozen Track B v4 helpers. Allocation methods/returns match across 256 default states within 1e-15; stopping decisions match for 12 screen/cost cases. Recorded limitations: generalized sensitivity grid is not frozen v4, equal split is default-specific, S2 best-fixed-budget differs from registered H2 fixed-3, and F914 lineage remains unresolved. No reproduction, seed generation, or outcome comparison performed. P4/P7 remain open.

Combined focused validation of the formula crosswalk plus P8 resource panel, isolated-comparator, and resource-accounting suites: **46 passed** (one existing anyio/pytest deprecation warning).

## F914 historical seed ownership note (2026-12-07)

Added a source-hashed F914 ownership record. The supplied archive's S1 output reports 4,096 roots used, and its earlier 9–10 digit text-only scan reports zero exact collisions within its narrow scope. Marked the interval 914000001–914004096 as reported-consumed/quarantined from reuse pending per-root lineage and independent archive-wide/transformed-stream review. No F914 seed or experiment was generated or rerun; P7 remains open.

Queried the stored v9.35 explicit-literal inventory: zero F914 hits, but that inventory covers the preceding v9.34 snapshot and predates the supplied v9.14 candidate archive. Recorded this as a scope limitation, not non-use/disjointness evidence.

## v9.14 RNG review crosswalk (2026-12-07)

Added a source-hashed set reconciliation between the archived v9.14 RNG review and current AST launcher inventory. The v9.14 JSON reports `reviewed_scripts_total=38` but contains 5 `manual_reviews` entries and 20 automated candidates; the crosswalk maps current shared, unreviewed and current-only source paths and preserves static-only limitations. No experiment code was executed. P7 remains open.

## BMPS optimizer RNG synthetic integration (2026-12-07)

Added `development_rng_manifest_v945.py` for caller-supplied fixed synthetic manifests and an end-to-end test through the active BMPS protocol, v9.44 manifest bindings and SQLite collision registry. Updated BMPS preflight seed-policy description and added source-hashed evidence. **33 focused tests passed**. The legacy `root_seed + iteration` branch remains for compatibility; global launcher enforcement, runtime migration, cross-host uniqueness and independent review remain open. No confirmatory seeds/experiments were run.


## BMPS legacy RNG fail-closed guard (2026-12-07)

Changed the active BMPS core protocol so an unbound call without `legacy_rng_mode="historical_compatibility"` fails before random draws. Historical `root_seed + iteration` behavior remains available only through that explicit option; manifest-bound calls reject the option. Updated the BMPS pipeline and development fixtures to opt into historical compatibility where they intentionally test/reproduce the old path. Focused validation: **31 passed, 8 warnings** across BMPS protocol, preflight, pipeline, shortlist variants, synthetic manifest integration and v9.44 bindings. One anyio pytest deprecation and small-fixture scikit-learn kernel-bound warnings remain. This narrows a core API bypass but does not establish launcher-wide enforcement, runtime reachability completeness, or make P7 pass. No experiments or seeds were generated.


## Bandit RNG lineage review (2026-12-07)

Added a source-level audit of four bandit stochastic channels and documented the prerequisite shared-world manifest contract for safe migration. P7 evidence index and closure dossier now reference the review and reviewed-source hashes. No code behavior changed and no comparison was run.

- Fixed the v6.91 historical pipeline adapter to explicitly opt into the BMPS protocol legacy RNG path only when no manifest bindings are supplied. Focused bandit/BMPS lifecycle suite: 17 passed, 1 skipped.


## Owner decision and external panels (2026-12-07)

Recorded the P10 waiver as a deviation and execution authorization as conditional until applicable gates close. Added Dynamic VOC/BBRL status and safe validation evidence (137 passed). No confirmatory seed generation or comparison occurred.


## BMPS full-grid variance and scoped Track B P6 (2026-12-07)

Added v949 development-only paired variance evidence over 28 BMPS arm-count/cost cells (32 pairs/cell; 896 total) and an explicitly illustrative power sensitivity (maximum N 9,973/cell under MDE=.01). No means were analyzed and no N/MDE was approved; P5 stays open. Reconciled P6 to the preserved v9.17 Track B H2 blinded pilot and saved 206-root internal result; P6 is closed only for that exact panel. Updated the source-hashed gate index and closure dossier, including owner-waiver/conditional-authorization language. No confirmatory seeds or outcomes were generated.


## BMPS/depth-2 resource-only development pilot (2026-12-07)

Added a four-world, alternating-order per-method isolation pilot for BMPS and the bounded-depth-2 candidate. Eight spawned runs completed, with zero exact-literal seed overlap and 47 registered handoffs; all resource ceilings passed. No rewards or performance statistics were saved or compared. Preserved the initial resource-audit rejection and documented why unlike native units cannot use equal-simulation work caps. P8 remains open pending approved canonical resource settings, adequate repeated measurements and full study scope.


Focused final validation: resource-panel/isolation/accounting, manifest-RNG integration, and BMPS depth-2 oracle tests passed (**47 passed**, three non-failing existing/tiny-fixture warnings).


## Owner-delegated six-prerequisite update (2026-12-07)

Recorded a local BMPS protocol choice and aggregate power plan, with explicit source-fidelity caveats, and expanded the resource-only pilot to 32 paired worlds / 64 isolated jobs. All per-world caps passed, archive-literal overlap was zero, 450 handoffs were registered, and no rewards were saved. Updated the dossier/index and blockers report. P7 and canonical P2/P3/P8/P9 remain open; no confirmatory seeds or comparisons started.


## RNG census and P9 delta (2026-12-07)

Updated active source transform census to 314 Python files / 76 expressions across 47 files, classifying the two new fixed development-root expressions. Added a P9 development source/environment delta and reproducible aggregate power calculator. Focused regression passed 47 tests (three non-failing warnings). Historical/derived seed disjointness and final locked confirmatory bundle remain open.


Updated the Stage 2 dossier and blockers report to the v9.50 76-expression transform census and additive P9 environment delta. The current action list now reflects the owner’s P10 waiver and the remaining P7 lineage/runtime/cross-host gaps.


## Saved comparison analysis (2026-12-07)

Added a paper-facing analysis of the saved v949 BMPS/depth-2 development outcomes and read-only arithmetic verification of the archived v9.17 Track B H2 result. BMPS is explicitly post-hoc/exploratory: 32 paired worlds per cell, all four arm-count adjusted intervals include zero, with cost heterogeneity and descriptive resource proxies. Track B recomputation matches archived mean/SD/t/p across 206 stored rows; no bootstrap or experiment rerun. No seeds/runs generated; P7/P8/P9 stay open and P11 conditional. See AETHER_v8_98/current/v6.2/publication/development_comparisons/v950_bmps_depth2_vs_bmps/SAVED_COMPARISON_ANALYSIS_20261207.md.


## Dynamic VOC and BBRL saved evidence review (2026-12-07)

Added read-only summary of the 8-seed restricted Dynamic VOC development pilot and one-seed BBRL smoke record. No saved file contains a matched AETHER-vs-Dynamic-VOC or AETHER-vs-BBRL benchmark. These outputs cannot establish superiority; Stage 2 gates unchanged and no runs/seeds started. See AETHER_v8_98/current/v6.2/publication/development_comparisons/external_panel_saved_evidence/DYNAMIC_VOC_BBRL_SAVED_EVIDENCE_COMPARISON_20261207.md.


## BMPS prerequisites resolution (2026-12-07)

Documented the local paper-aligned comparator claim ceiling; exact-oracle findings for both finite grids; dual reward, seven-cost grid and shortlist semantics; local delta_min=0.01 and 2,000 paired worlds/cell planning; and resource-parity requirements. Focused validation: 28 passed. P2/P3/P8 remain open where oracle independence, source details, and canonical multi-condition resource data are unavailable. No confirmatory seeds/runs. See `AETHER_v8_98/current/v6.2/publication/BMPS_PREREQUISITE_RESOLUTION_20261207.md` and the updated gate evidence index.

## BMPS full-grid development resource profile (2026-12-07)

Ran an outcome-free resource pilot across 28 arm-count/cost cells, 8 paired synthetic worlds per cell (224 pairs, 448 isolated method jobs). All completed; order was balanced; no rewards were retained. Depth-2 had lower median end-to-end wall time in all 28 cells; overall medians: 2.184 s depth-2 / 2.490 s BMPS; CPU medians 2.141 s BMPS / 2.078 s depth-2; RSS medians 151.9 MiB BMPS / 150.9 MiB depth-2. These are local fixed-weight inference measurements only, not a quality result or canonical full-lifecycle parity: BO training/shortlist resources and approved study caps remain open. P8/P9/P7 unchanged/open; no confirmatory work. See `AETHER_v8_98/current/v6.2/publication/development_pilots/v951_bmps_depth2_resource_grid_r8/RESOURCE_GRID_ANALYSIS.md`.

## BMPS k=4/5 exact-oracle grid (2026-12-07)

Added a deterministic 168-cell depth-2 versus exact-DP grid for four/five arms, seven costs, two fixed states/arm count, and 1–6 remaining computations. Exact action agreement was 168/168 with zero regret in this finite grid; the new regression passed. Together with the 1,640-cell two-arm lattice and 75-cell v9.27 grid, this strengthens small-horizon development validation but does not cover the h=25 domain exhaustively or provide an independent oracle. P2 remains scoped/open. No seeds generated.


## BMPS scoped gate dispositions (2026-12-07)

P2 is closed for the specified depth-2 development candidate based on deterministic exact-oracle grid checks; this is not h=25 exhaustive or optimality evidence. P3 is closed only for the “paper-aligned local BMPS” comparator after the source-to-code formula audit and explicit local-setting disclosure. Exact author-code reproduction and independent review are not claimed. P5 is closed for the local development power plan. P7/P8/P9 remain open, so owner authorization is not effective for confirmatory seeds/runs; Stage 2 remains open/unfrozen.


## Fail-closed BMPS analysis and final gate reconciliation (2026-12-07)

Added a prospective offline BMPS analysis CLI with exact 4x7 cell/pair completeness, finite-value and identity checks, paired-difference consistency, stratified bootstrap intervals/tests, multiplicity control, MDE decision fields, and SHA-256 binding to the input and analysis script. The CLI verifies the supplied seed manifest and bootstrap root and now also requires a gate index with P7/P8/P9 closed, confirmatory seed generation authorized, and P11 effective. Current gate state correctly fails this guard. Synthetic tests cover incomplete-pair rejection, analysis outputs, and gate denial/acceptance shape. Focused tests: 6 passed, one pre-existing pytest/AnyIO deprecation warning. No confirmatory outputs, seeds, or runs were created. Updated the gate index with new artifact hashes and reconciled current blocker status; P7/P8/P9 remain open, Stage 2 open/unfrozen, Stage 3 unauthorized.


## P4/P7/P8/P9 continuation (2026-12-07)

See `AETHER_v8_98/current/v6.2/publication/AETHER_P4_P7_P8_P9_PROGRESS_20261207.md`. Track B fixed-prior semantics now have an expanded 288-case public-state/pair-completion regression; P4 remains open only for the registered stopping-estimand mismatch and F914 lineage. The current static launcher scan covers 319 Python files/38 experiment files, with 35 seed-bearing main-guard candidates lacking manifest signals; these are static candidates, not proof of runtime bypasses. The new reduced BMPS lifecycle profile completed 8 isolated development jobs with no rewards retained; an initial uint32 seed-range failure is preserved. A 25-file P9 development readiness bundle now hashes the current protocol/analysis/resource environment, but it is not a dependency lock or confirmatory run bundle. P7/P8/P9 remain open, P10 remains waived/not reviewed, P11 remains conditional; Stage 2 is open/unfrozen and Stage 3 unauthorized.


### Latest non-Python launcher scan

The static scan added a manifest of 145 shell/configuration files (12 `.sh`, 115 `.yaml`, 6 `.yml`, 12 `.toml`; no `.ps1`, `.bat`, `.cmd`, or `.ipynb` under current/v6.2). Ten launch-like lines were only pytest invocations or the unexecuted supplemental v9.14 reproduction script. This is still static evidence; no experiment launch or bundled reproduction script was executed. P7 remains open for 35 Python entrypoint candidates, runtime reachability, complete stream lineage/disjointness, and a deployed cross-host registry. The current focused suite passed **17 tests** with one pre-existing pytest/AnyIO deprecation warning.


## Single-laptop RNG registry path (2026-12-07)

Added a canonical per-user Windows local-disk registry helper at `%LOCALAPPDATA%\AETHER\RNGRegistry\handoffs.sqlite3`. It fails closed for missing configuration, UNC paths, network volumes, and unsupported platforms; it never resets prior registrations. Existing process-shared SQLite and manifest-binding tests plus new path tests: **18 passed, 1 skipped** with three non-failing warnings. This narrows the P7 infrastructure requirement for the chosen one-laptop panel; it does not prove all launcher integration, historical seed lineage, or derived-stream disjointness.


## P7–P9 canonical resource and reproducibility update (2026-12-07)

Fixed and registered the active BMPS manifest-bound derived feature-MC uint32 child seed before use; custom episode adapters in manifest mode must attest complete lineage. Added targeted regression evidence (21 tests passed; local registry/paired episode suite 3 passed, 1 skipped). Completed 28/28 canonical-budget BMPS lifecycle resource-only cells on the designated laptop with no failures/timeouts and no reward retention. Added per-cell resource summary and refreshed the partial P9 source-hash bundle. P7/P8/P9 remain open for lineage/runtime/launcher closure, repeats and matched depth-2 parity/caps, and locked clean reproduction/confirmatory bundle. Stage 2 remains open; no confirmatory seeds/runs or Stage 3 authorization.
