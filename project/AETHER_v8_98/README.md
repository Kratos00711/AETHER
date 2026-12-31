## Latest engineering checkpoint — v8.90 (5 December 2026)

Resume from `CURRENT_STATUS_v8_90.md`, `STATE_v8_90_CONTINUATION.md`, and `AETHER_v8_90_FDM_Prior_and_Sampler_Invariant_Audit.md`. Added a deterministic local FDM prior/sampler invariant audit across GC, GDL and Grid. Accurate/inaccurate prior semantics and structured test-MDP preservation passed; 133 sampled transition rows normalized within 2.23e-16 and zero-concentration outcomes remained impossible. BBRL/FDM-focused regression: 334 passed. This is local implementation validation only, not native BBRL or empirical parity. Native source admission remains BLOCKED; official S1/S2/S3 bytes remain unavailable; full repository suite remains NOT VERIFIED.

## Latest engineering checkpoint — v7.78 (5 December 2026)

Resume from `current/v6.2/CURRENT_STATUS_v7_78.md`, `current/v6.2/STATE_v7_78_CONTINUATION.md`, and `current/v6.2/docs/AETHER_v7_74_to_v7_78_BEB_SBOSS_BFS3.md`. v7.74–v7.78 adds independent tabular BEB-KN, SBOSS and BFS3/FSSS reference ports from published pseudocode, a Double-loop adapter, and a 100-step development smoke alongside BAMCP. Focused comparator/domain regression: 30 passed. Full suite not verified. Public repository metadata was reviewed, but source checkout/commit pin and author C++ parity remain unavailable; no source code was copied. BBRL transition-specific BEB is explicitly distinct and unresolved. No confirmatory experiments/seeds, tuning campaign, gate promotions or paper drafting. G0–G6 unchanged; historical P0–P11, Track A and frozen Track B v4 remain preserved.

## Latest engineering checkpoint — v7.73 (5 December 2026)

Resume from `current/v6.2/CURRENT_STATUS_v7_73.md`, `current/v6.2/STATE_v7_73_CONTINUATION.md`, and `current/v6.2/docs/AETHER_v7_69_to_v7_73_Canonical_BAMCP_Domains.md`. v7.69–v7.73 add an Appendix-B grounded Double-loop protocol runner, Grid5/Grid10 environments, exact configurable Friedman–Singer sparse multinomial posterior/predictive/sampling plus a separately identified Strens-restricted prior, and a figure-transcribed Dearden Maze (33 cells × 8 flag states) with 0.1 perpendicular slip and immediate goal reset. Focused canonical/BAMCP regression: 57 passed; 843 tests collect; full suite NOT VERIFIED. AST 287 Python files and JSON 1,318 files parsed without errors. Previous v7.68 files: 3,997; missing 0; modified 0; new 11; historical/source archive modifications 0. G0–G6 unchanged; no confirmatory runs/seeds, tuning, gate promotions or paper drafting. Historical P0–P11, Track A and frozen Track B v4 remain preserved. Exact author C++ parity and sparse-support hyperprior remain unresolved.

## Latest engineering checkpoint — v7.63 (5 December 2026)

Resume from `current/v6.2/CURRENT_STATUS_v7_63.md`, `current/v6.2/STATE_v7_63_CONTINUATION.md`, and `current/v6.2/docs/AETHER_v7_59_to_v7_63_Canonical_Reproduction_Amendment.md`. v7.59–v7.63 starts source-grounded canonical comparator reproduction, adds a separate independent-Normal KG policy specialization and bounded 2-/5-arm development diagnostic, records source-reported BMPS/VOC/BAMCP benchmark protocols and gaps, and clarifies exact G0–G6 exit/dependency order. Broader comparator regression set: 129 passed; 802 tests collected; full suite not run to completion. G0–G6 unchanged; no confirmatory runs/seeds, tuning campaign, gate promotion, or paper drafting. Historical P0–P11, Track A and frozen Track B v4 remain preserved.

## Current active increment — v7.33 (4 December 2026)

See `current/v6.2/CURRENT_STATUS_v7_33.md`, `current/v6.2/STATE_v7_33_CONTINUATION.md`, and `current/v6.2/docs/AETHER_v7_33_Engineering_Amendment.md`. v7.31 adds a 33-script static import-graph audit; v7.32 binds optional full run identity to completed records and audits actual phase measurements for all seven families; v7.33 adds artifact-bound converted-work provenance and records cross-platform/GPU environment limitations. Full integrated suite: **722 passed, 0 failed, 0 skipped**, one warning, 132.00 seconds. G0–G6 unchanged; no confirmatory experiments, new seeds, tuning, gate promotion or paper drafting. Historical P0–P11, Track A and frozen Track B v1–v4 remain preserved.

# AETHER Integrated Research Workspace — v6 is the active development line

**Workspace assembled:** 4 December 2026  
**Active line:** `current/v6.2/` (current working package; latest engineering checkpoint v7.33; historical package snapshots and source archives remain preserved)  
**Historical evidence:** preserved under `historical/` and must not be overwritten.


## Latest engineering checkpoint — v7.33

Resume from `current/v6.2/CURRENT_STATUS_v7_33.md` and `current/v6.2/STATE_v7_33_CONTINUATION.md`. The v7.31–v7.33 batch expands experiment launch-path review, full run-identity contract audits, actual lifecycle phase record checks and converted-work evidence artifact provenance. Full integrated suite: 722 passed, 0 failed, 0 skipped, one warning. Compileall passed; AST 223 Python files and JSON 1,293 files parsed. Cross-platform and GPU determinism remain unverified in this Linux CPU-only environment. G0–G6 unchanged; no confirmatory runs, seed allocation, tuning, or gate promotions. Historical evidence and frozen Track B v4 remain unchanged.


## Current continuation checkpoint — v6.96 (2026-12-04)

The active development line remains `current/v6.2/`. The connected v6.94–v6.96 batch repaired Exact-DP state-cap enforcement (active recursion frames now count before expansion), added independent exact-value oracle tests, and exposed the root optimal metalevel action. DQN now has schema-v2 in-memory resumable checkpoints containing optimizer, replay, RNG and in-flight episode state; a 13 + restore + 24 CPU-step run matched an uninterrupted 37-step run at model/replay/counter level. DQN training counters are per-call with a separate cumulative total.

Selected regression suite: **164 passed**, one existing sklearn GP convergence warning. Compileall passed; AST 176 Python files and JSON 1,266 files parsed. Full integrated suite remains NOT VERIFIED; the prior isolated resource-harness timeout remains NOT VERIFIED. Exact-DP horizon-25 feasibility, atomic disk checkpointing, CUDA/GPU bitwise continuation and process-tree resource parity remain unestablished. DQN is still an explicit implementation variant, not author-code reproduction. No benchmark-scale/confirmatory runs, tuning campaign or gate promotion. All gates remain unchanged. Resume from `CURRENT_STATUS_v6_96.md`, `STATE_v6_96_CONTINUATION.md`, and `governance/GATE_LEDGER.md`; detailed report: `current/v6.2/docs/review/AETHER_v6_94_v6_96_ExactDP_DQN_Continuation_Audit.md`.

## Directory map

- `historical/main_P0-P11_TrackA/` — complete P0–P11 source release and Track A v3.
- `historical/TrackB_release_v4/` — 30 Nov integrated release, including the frozen Track B v4 confirmatory archive, execution ledgers, reports, manuscripts and synthesis.
- `historical/TrackB_G1-G4/` — separate Track B G1–G4 development/audit repository (the earlier G1 no-go / G2-G3 scoped results / G4 incomplete state).
- `current/v6.2/` — active v6 development package, advanced through v7.33 engineering checkpoints; increment-specific status and audit files are maintained in this package.
- `source_archives/` — exact uploaded ZIPs retained as immutable source snapshots.
- `governance/` — source hierarchy, synchronization audit, gate ledger and next-work plan.

## Operating rule

**Continue `current/v6.2/` as the active working branch.** Do not restart from v6.0, and do not treat v6.1/v6.2 as a replacement for the historical projects. v6 is a new research cycle informed by the historical work. It may cite, compare and selectively reuse methods, but it must keep its own code, seeds, configs, development results and future confirmatory protocol.

## Reproduce active v6 tests

From `current/v6.2/`:

```bash
PYTHONPATH=src:. python -m pytest -q
```

The v6.23 increment adds a restricted Sezener–Dayan PST value-semantics reference. The v6.19 increment relabels the restricted VOC pilot comparator from `uct` to `hierarchical_ucb`, because it is not canonical UCT/MCTS. Targeted VOC suite: 24 passed; compileall passed. The complete integrated suite is NOT VERIFIED for v6.19; do not infer a pass from earlier version records.

## Reproduce historical Track B G1–G4 development tests

From `historical/TrackB_G1-G4/`:

```bash
PYTHONPATH=src:. python -m pytest -q -p no:cacheprovider tests
```

The clean rerun returned **47 passed**.

## Reproduce main P0–P11 tests

From `historical/main_P0-P11_TrackA/AETHER_Research/`:

```bash
python -m pytest -q
```

The clean rerun returned **206 passed**.

These are software test results only. They do not prove scientific hypotheses, algorithmic superiority, baseline fidelity or publication readiness.

## Evidence boundaries

1. P0–P11 and Track A original confirmatory outcomes remain historical and unchanged.
2. Track A exploratory analyses are not P9 confirmatory results.
3. Track B v1–v3 development failures remain historical.
4. Track B v4 has its own frozen confirmatory protocol and its own restricted, synthetic proof-of-mechanism claims.
5. The separate Track B G1–G4 ZIP documents an earlier development state and must not be conflated with v4.
6. v6 development pilots are not confirmatory evidence. v6 has no frozen confirmatory seed manifest.
7. No pooled headline score across P0–P11, Track A, Track B and v6 is scientifically valid without a newly specified common estimand and harmonized benchmark.


## Active development update — v6.3 (2026-12-01)

The active development branch is now `current/v6.2/` with its v6.3 numerical-validation hardening recorded in `CURRENT_STATUS_v6_3.md` and `docs/Audit_Repair_Addendum_v6_3_2026-12-01.md`. The directory name remains `v6.2` to preserve the original imported package path; the internal current version is v6.3.

Latest verification: `bash run_tests.sh` completed successfully with **69 passed** and compileall passed. This is software validation only. G0–G6 scientific status is unchanged; no confirmatory seeds were generated.

Resume first from `current/v6.2/CURRENT_STATUS_v6_3.md`, then `current/v6.2/STATE.md`, then `governance/GATE_LEDGER.md`.


## Current development state (2026-12-01)

Active line: **v6.5**. Latest BMPS feature-fidelity audit: `current/v6.2/docs/BMPS_Feature_Fidelity_Audit_v6_5.md`. Full suite: 85 passed. G2 and G4 remain open; no confirmatory seeds have been generated. See `current/v6.2/STATE.md` for continuation.

Static/Dynamic VOC audit: `current/v6.2/docs/Static_Dynamic_VOC_Audit_v6_5.md`. Latest suite: 107 passed. G4 remains open.


## Current active state — v6.6 (1 December 2026)

The active working package remains under `current/v6.2/` for path continuity; its internal development version is **v6.6**. Resume from `current/v6.2/CURRENT_STATUS_v6_6.md`, then `current/v6.2/STATE.md`, then `governance/GATE_LEDGER.md`.

v6.6 corrected the V-IDS conditional expected reward calculation, added IDS/V-IDS Monte Carlo convergence diagnostics and KG exhaustive one-step Beta-Bernoulli checks. Full current test suite: **94 passed**. G0–G6 remain open/not frozen as recorded in the current status; no confirmatory seeds generated. Historical archives remain unchanged.


## Current active state — v6.7 (1 December 2026)

Resume from `current/v6.2/CURRENT_STATUS_v6_7.md`, then `current/v6.2/STATE.md`, then `governance/GATE_LEDGER.md`. The IDS/V-IDS pair-mixture optimizer now uses analytic candidates and explicit zero-information handling; 2,500 randomized cases were checked against independent pairwise enumeration. Full suite: 107 passed. G0–G6 remain open/incomplete; no confirmatory seeds generated.

## Current development handoff

The active development increment is v6.9. Read `CURRENT_STATUS_v6_9.md` and the current package's `CURRENT_STATUS_v6_9.md` for the latest IDS/V-IDS quadrature stress results and known limitations. Historical packages and frozen evidence remain preserved.

## Current development state — v6.10 (1 December 2026)

The active increment is v6.10. The IDS/V-IDS independent Beta posterior reference now integrates on the logit line using stable log-density evaluation, with strict rejection when QUADPACK cannot certify its error tolerance. Full suite: 112 passed; compileall passed. Some highly singular posterior configurations remain explicitly unsupported. See `CURRENT_STATUS_v6_10.md` and `current/v6.2/docs/IDS_VIDS_Endpoint_Robust_Quadrature_v6_10.md`. G4 remains open; no confirmatory seeds have been generated.

## Current development state — v6.11 (1 December 2026)

Resume from `CURRENT_STATUS_v6_11.md`, then `current/v6.2/CURRENT_STATUS_v6_11.md`, `current/v6.2/STATE.md`, and `governance/GATE_LEDGER.md`. v6.11 adds an independent mpmath arbitrary-precision tanh-sinh IDS/V-IDS reference. Four supported-domain cases agree with the SciPy logit reference to near double precision; full suite: 118 passed and compileall passed. Highly singular Beta shapes below 0.5 remain explicitly unsupported by the high-precision reference. G4 remains open; no confirmatory seeds generated.


## Current development state — v6.13 (1 December 2026)

The active v6 branch remains `current/v6.2/`. v6.13 vectorizes the optimizer dense-grid test and reduces the paired VOC pilot unit test to a lightweight smoke test. Targeted tests: optimizer 13 passed; VOC 6 passed. Full aggregate suite remains NOT VERIFIED after repeated 300-second timeouts. See root and package `CURRENT_STATUS_v6_13.md`. No scientific gate promoted; no confirmatory seeds generated.


## Current active increment: v6.14
See `CURRENT_STATUS_v6_14.md`. KG is validated only as a one-step Beta-Bernoulli index; do not treat it as an exact multi-step planner.


## Latest continuation point — v6.15 (2026-12-02)

See `CURRENT_STATUS_v6_15.md` and `current/v6.2/CURRENT_STATUS_v6_15.md`. Latest work repairs BMPS off-by-one horizon semantics. Targeted BMPS tests pass (16); compileall passes; full suite remains NOT VERIFIED after 300-second timeout. G4 remains open and no confirmatory seeds exist.

## Current development state — v6.16 (2 December 2026)

Resume from `CURRENT_STATUS_v6_16.md`, then `current/v6.2/CURRENT_STATUS_v6_16.md`, `current/v6.2/STATE.md`, and `governance/GATE_LEDGER.md`. v6.16 adds a budget-separated BMPS paper-protocol harness and independent stochastic streams. Targeted BMPS tests: 19 passed. A reduced smoke run verified train/selection/test seed disjointness. The complete suite timed out at 300 seconds around 52% and is NOT VERIFIED. Full paper-scale reproduction and G4 remain open; no confirmatory seeds generated.

## Current active increment — v6.17 (2 December 2026)

Resume from `CURRENT_STATUS_v6_17.md` and `current/v6.2/CURRENT_STATUS_v6_17.md`. The new independent adaptive-quadrature VOC reference validates only the restricted independent-Gaussian deterministic root-group special case. Targeted VOC tests: 15 passed; compileall passed. The full integrated suite timed out at 300 seconds around 49% and remains NOT VERIFIED. G4 remains open; no confirmatory seeds generated.


## v6.18 continuation

The active development package is `current/v6.2/`. See `current/v6.2/CURRENT_STATUS_v6_18.md` and `current/v6.2/docs/Static_Dynamic_VOC_Policy_Audit_v6_18.md` for the latest Static/Dynamic VOC terminal-policy and stopping-rule audit. G4 remains open; no confirmatory seeds have been generated.


## Current development state — v6.19 (2026-12-02)

The active working package remains `current/v6.2/` (directory path retained for continuity); the internal development version is v6.19. The VOC pilot's former `uct` comparator is now labelled `hierarchical_ucb`, a custom diagnostic heuristic rather than canonical UCT/MCTS. The legacy `run_uct` function emits a deprecation warning. Targeted VOC tests: 24 passed; compileall passed. Full integrated suite remains NOT VERIFIED. G4 remains OPEN / NOT PASSED; G0–G6 unchanged; no confirmatory seeds generated. Resume from `current/v6.2/CURRENT_STATUS_v6_19.md`, `current/v6.2/STATE.md`, and `governance/GATE_LEDGER.md`.

## Current active increment — v6.20 (2026-12-02)

Resume from `current/v6.2/CURRENT_STATUS_v6_20.md`, then `current/v6.2/STATE.md`, `current/v6.2/docs/UCT_MCTS_Reference_Implementation_v6_20.md`, and `governance/GATE_LEDGER.md`. A generic finite-horizon UCT implementation for explicit finite-state MDPs and an exact Bellman oracle were added. Combined targeted UCT/VOC tests: 16 passed; compileall passed. This is not yet a canonical Gaussian VOC UCT reproduction. Full integrated suite remains NOT VERIFIED. G0–G6 status unchanged; no confirmatory seeds generated.

## Current development state — v6.22 (2 December 2026)

The active package remains `current/v6.2/` for path continuity; its internal development increment is **v6.22**. Resume from `current/v6.2/CURRENT_STATUS_v6_22.md`, then `current/v6.2/STATE.md`, `governance/GATE_LEDGER.md`, and `governance/NEXT_V6_EXECUTION_LOG.md`.

v6.22 adds a restricted finite-horizon Gaussian metareasoning MDP with correlated linear-Gaussian observations, exact immutable posterior states, continuous observations, and terminal posterior-mean recommendation, connected to generic UCT. Targeted Gaussian MDP + posterior + UCT tests: **19 passed in 4.58s**; compilation passed. This is not canonical Sezener–Dayan partial-search-graph MCTS. Full integrated suite is **NOT VERIFIED**; G0–G6 status unchanged; no confirmatory seeds generated. Historical evidence remains unchanged.

### Current v6.23 increment

See `current/v6.2/CURRENT_STATUS_v6_23.md` and `current/v6.2/docs/PST_Value_Semantics_Reference_v6_23.md` for the restricted Sezener–Dayan partial-search-tree value-semantics reference. This is not a full canonical MCTS/VOC reproduction; G4 remains open.

### Latest development state — v6.24

The current active package adds the Sezener–Dayan stochastic binary bandit-tree environment and exact ground-truth root Q-value evaluator. Read `CURRENT_STATUS_v6_24.md` and `current/v6.2/docs/Bandit_Tree_Environment_v6_24.md`. Targeted regression group passed 36/36; full integrated suite remains NOT VERIFIED. RBF coordinate operationalization caveat is documented; G4 remains OPEN / NOT PASSED.


### Latest development state — v6.25

The active package now includes stochastic-transition PST static-value recursion and one-step Definition 3 VOC(phi) for correlated Gaussian leaf posteriors. A height-4 PST (32 frontier state-actions) reconstructs exact full bandit-tree root Q-values when populated with exact frontier Q* values. A source-notation audit corrected Appendix D observation noise to variances 0.1 and 0.01 (not SDs); v6.24 diagnostics are preserved as historical and are not valid under the corrected noise interpretation. Targeted tests: 41 passed; compileall passed; full suite remains NOT VERIFIED after 300-second timeout at about 57%. See `CURRENT_STATUS_v6_25.md` and `current/v6.2/docs/Stochastic_PST_VOC_Phi_v6_25.md`. G4 remains OPEN / NOT PASSED.


## Latest active increment

See `CURRENT_STATUS_v6_26.md` for the latest development state and `current/v6.2/docs/UCT_Rollout_Sampler_Integration_v6_26.md` for the UCT-per-successor rollout integration, calibration evidence, and limitations.

## Latest development state — v6.27 (2026-12-02)

The current active line is v6.27. Its latest blocker is adaptive UCT rollout calibration: depth-4/5 tests show material finite-budget mean bias and poor descriptive interval hit rates in several conditions. Do not interpret the Gaussian posterior covariance as calibrated after these rollout observations. See `CURRENT_STATUS_v6_27.md`, `current/v6.2/docs/UCT_Rollout_Dependence_Audit_v6_27.md`, and `current/v6.2/results/dev/uct_rollout_dependence_audit_v6_27.json`. Full integrated suite is NOT VERIFIED; G4 remains OPEN / NOT PASSED; no confirmatory seeds generated.


Latest active increment: **v6.28**. See `CURRENT_STATUS_v6_28.md` and `current/v6.2/docs/UCT_Rollout_Error_Decomposition_v6_28.md`. The Gaussian likelihood remains uncalibrated; G4 is OPEN / NOT PASSED.

## Current continuation: v6.29

The active v6 development line now includes the disjoint-world frozen-policy transfer audit. See `CURRENT_STATUS_v6_29.md`; raw results and method limitations are in `current/v6.2/results/dev/frozen_policy_transfer_v6_29.json` and `current/v6.2/docs/Frozen_Policy_Transfer_Audit_v6_29.md`. The result is a negative cross-world transfer pilot, not a canonical baseline acceptance or posterior-calibration result. G4 remains OPEN / NOT PASSED.

## Current active cycle: v6.32

The active v6 development line is v6.32. See `CURRENT_STATUS_v6_32.md` for the continuation state and `current/v6.2/docs/UCT_Policy_Extraction_Audit_v6_32.md` for the latest diagnostic. Historical archives and prior evidence remain preserved.

## Current active cycle: v6.33

The active v6 development line now includes a tuning-only / disjoint-held-out exploration audit. Exploration coefficients were selected using tuning environments only; the selected value matched the lowest held-out grid mean in only one of four depth/reward-model conditions. This indicates small-sample ranking instability, not a confirmatory generalization result. The same number of rollout-return samples was allocated per candidate, but actual internal UCT tree-simulation counts vary when first transitions are terminal; node counts and timing are recorded. See `CURRENT_STATUS_v6_33.md`, `current/v6.2/experiments/uct_heldout_hyperparameter_audit_v633.py`, and `current/v6.2/results/dev/uct_heldout_hyperparameter_audit_v6_33.json`. G4 remains OPEN / NOT PASSED; the Gaussian rollout likelihood remains uncalibrated and the full integrated suite is NOT VERIFIED.


### Current development pointer — v6.34 (2 December 2026)

The active v6 line now includes an independent-seed replication of the v6.33 frozen UCT exploration settings. See `current/v6.2/CURRENT_STATUS_v6_34.md` and `current/v6.2/docs/UCT_Frozen_Parameter_Replication_v6_34.md`. Historical archives and earlier evidence remain preserved. G4 remains OPEN / NOT PASSED; no confirmatory seeds have been generated.


Latest continuation: v6.35 nested UCT policy variance decomposition. See `CURRENT_STATUS_v6_35.md` for current findings, validation, gate status, and next step.

### Latest active development: v6.37

See `CURRENT_STATUS_v6_37.md` and `current/v6.2/docs/UCT_Nested_Precision_Audit_v6_37.md`. v6.37 is a larger nested UCT development replication (48 worlds × 8 search streams) with a frozen exploration grid and world-cluster bootstrap analysis. It is not confirmatory and does not close G4.

### Latest active development: v6.38

See `CURRENT_STATUS_v6_38.md` and `current/v6.2/docs/UCT_Policy_Observability_Audit_v6_38.md`. Complete UCT policy maps are now retained and their world-level association with regret is analysed. Results are heterogeneous and exploratory; this is a replay of v6.37 seeds, not independent or confirmatory evidence. G4 remains OPEN / NOT PASSED.


### Latest active development: v6.39

See `CURRENT_STATUS_v6_39.md` and `current/v6.2/docs/UCT_Coverage_Robust_Association_Audit_v6_39.md`. v6.39 separates fallback-inclusive policy-map representation from actual UCT visit coverage and adds rank-robust association analysis. v6.38 lacks per-state visited masks, so visited-only disagreement is not identifiable. This is a development reanalysis, not an independent replication. G4 remains OPEN / NOT PASSED.


## Latest active increment: v6.40

Per-state UCT visitation instrumentation is now included. See `CURRENT_STATUS_v6_40.md` and `docs/UCT_Per_State_Visitation_Audit_v6_40.md` for findings, limitations, validation, and next steps. v6 remains the active development line; historical evidence remains preserved.

## Latest active increment: v6.41

v6.41 adds a within-world run-level analysis of UCT regret versus leave-one-run-out policy disagreement on commonly visited states, controlling additive world-level differences. All 12 exploratory condition-level associations are positive in the deterministic v6.40 replay. This is not an independent replication or causal result; see `CURRENT_STATUS_v6_41.md`, `current/v6.2/docs/UCT_Within_World_RunLevel_Audit_v6_41.md`, and the raw result JSON. G4 remains OPEN / NOT PASSED; full integrated suite NOT VERIFIED.

## Latest active increment — v6.44

The v6.43 precision plan has been executed using 96 fresh independent worlds per depth×reward stratum, atomic resumable checkpoints, full policy/visitation records, and an explicit seed ledger. All 1,152 units verify. The within-world effort-adjusted disagreement/regret association is positive in all 12 exploratory cells, but remains observational and non-confirmatory. No exploration coefficient selected; no research gate promoted. See `CURRENT_STATUS_v6_44.md` and `current/v6.2/docs/UCT_Effort_Adjusted_Independent_Replication_v6_44.md`. Full integrated suite NOT VERIFIED; G4 remains OPEN / NOT PASSED.


## Latest checkpoint: v6.45
Coverage sensitivity and paired-world cluster-bootstrap max-|t| inference on verified v6.44 run-level data. See `CURRENT_STATUS_v6_45.md`, `current/v6.2/docs/UCT_Coverage_Multiplicity_Sensitivity_v6_45.md`, and `current/v6.2/results/dev/uct_coverage_multiplicity_sensitivity_v6_45.json`. This is a secondary development reanalysis, not independent replication or confirmatory evidence.

## Current development checkpoint: v6.46

The latest checkpoint is an internal reproducibility and estimand-sensitivity review of the v6.44/v6.45 UCT disagreement analysis. It verifies exact reconstruction from 1,152 hashed checkpoints and adds a strict all-eight-run common-state-support sensitivity analysis. This is not external independent review, an independent replication, or confirmatory evidence. See `CURRENT_STATUS_v6_46.md` and `current/v6.2/docs/UCT_Metric_and_Inference_Internal_Review_v6_46.md`.


## Current continuation — v6.47

Resume from `CURRENT_STATUS_v6_47.md`, then `current/v6.2/CURRENT_STATUS_v6_47.md`, `current/v6.2/docs/UCT_Oracle_Action_Quality_Audit_v6_47.md`, `current/v6.2/STATE.md`, and `governance/GATE_LEDGER.md`. The v6.47 analysis is a secondary reanalysis of v6.44, not independent replication. Combined targeted tests: 16 passed; compileall passed; full integrated suite NOT VERIFIED. No gates promoted; no confirmatory seeds generated.


## Current continuation — v6.47

Resume from `CURRENT_STATUS_v6_47.md`, then `current/v6.2/CURRENT_STATUS_v6_47.md`, `current/v6.2/docs/UCT_Oracle_Action_Quality_Audit_v6_47.md`, `current/v6.2/STATE.md`, and `governance/GATE_LEDGER.md`. The v6.47 analysis is a secondary reanalysis of v6.44, not independent replication. Combined targeted tests: 16 passed; compileall passed; full integrated suite NOT VERIFIED. No gates promoted; no confirmatory seeds generated.

### Latest development status — v6.48

v6.48 adds a grouped-by-world cross-validation audit of whether peer disagreement improves prediction of oracle action mismatch beyond tree-node count, sampling time, and visited-state coverage. It is a secondary reanalysis of verified v6.44 checkpoints, not independent replication or causal evidence. See `CURRENT_STATUS_v6_48.md` and `current/v6.2/docs/UCT_Disagreement_Incremental_Predictive_Value_v6_48.md`.

## Current continuation — v6.80 (3 December 2026)

The latest active increment is **v6.80**. v6.79 clarified that the 33 experiment scripts are diagnostic/reanalysis scripts rather than canonical comparator launchers. v6.80 adds a callback-based, fail-closed comparator pipeline runner with post-call native-counter extraction and independent end-to-end timing. One real bandit-greedy operation has been exercised through it; production per-family benchmark integration remains outstanding. Focused resource/pipeline tests: 74 passed; compileall passed; AST 165 files and JSON 1,259 files parsed. The full integrated suite timed out at ~47% after 600 seconds and is NOT VERIFIED. No new seeds, benchmark-scale or confirmatory runs, and no gate promotion. Resume from `CURRENT_STATUS_v6_80.md`, `current/v6.2/CURRENT_STATUS_v6_80.md`, `current/v6.2/STATE_v6_80_CONTINUATION.md`, and `governance/GATE_LEDGER.md`.


## Latest active continuation — v6.82 (4 December 2026)

Resume from `CURRENT_STATUS_v6_82.md` and `STATE_v6_82_CONTINUATION.md`. v6.81 audited the actual comparator-family APIs and identified a repeated-phase aggregation defect. v6.82 repaired repeated-phase accounting and integrated the Bayesian bandit episode comparators (greedy, Thompson, KG, IDS, V-IDS) through the canonical pipeline runner, with exact semantic-equivalence tests against the legacy episode implementation. New integration tests: 7 passed; combined focused regression suite: 60 passed; compileall exit 0; AST 167 Python files and JSON 1,260 files parsed. Full integrated suite NOT RUN / NOT VERIFIED; isolated resource harness suite exceeded its 55-second test window and is not counted. Only bandits are integrated so far; no resource-parity claim, confirmatory runs, new seeds or gate promotions. See `current/v6.2/docs/review/AETHER_v6_81_Comparator_Family_Integration_Audit.md` and `current/v6.2/docs/review/AETHER_v6_82_Bandit_Family_End_to_End_Integration.md`.


## Latest integrated checkpoint — v6.86 (4 December 2026)

v6.82 bandit and v6.84 static/dynamic Gaussian-tree VOC families have development-level canonical pipeline adapters. v6.85 adds conditional phase execution for early stopping. Selected regression suite: 70 passed; compile/AST/JSON checks passed. Isolated resource harness suite and full integrated suite remain unverified. No confirmatory work or gate changes. See `current/v6.2/docs/review/AETHER_v6_83_v6_86_VOC_Integration_and_Pipeline_Hardening.md` and `STATE_v6_86_CONTINUATION.md`.


## Latest integrated checkpoint — v6.89 (4 December 2026)

BAMCP Arena, delayed Chain Arena BAMCP and generic finite-horizon UCT search-call adapters now use the common phase pipeline. Corrected duplicate UCT edge-reward backup in stateless and persistent UCT. Selected regression tests: 105 passed; compile/AST/JSON checks passed. Isolated resource-harness suite timed out and full integrated suite remains unverified. No confirmatory work or gate changes. See `current/v6.2/docs/review/AETHER_v6_87_BAMCP_UCT_Source_Audit.md` through `AETHER_v6_89_Regression_and_Checkpoint_Audit.md` and `STATE_v6_89_CONTINUATION.md`.


## Latest integrated checkpoint — v6.93 (4 December 2026)

Exact-DP now has an optional fail-closed memoized-state cap and a truthful solver-call adapter. The explicit DQN variant now has common-pipeline training and held-out evaluation phases; training steps and inference decisions remain separate units. Selected suite: 167 passed; full integrated suite NOT VERIFIED. Exact-DP horizon-25 feasibility, DQN author-code fidelity, process-isolated resource parity and peak RSS/GPU remain open. No benchmark-scale/confirmatory runs or gate promotions. See `CURRENT_STATUS_v6_93.md`, `STATE_v6_93_CONTINUATION.md`, and `AETHER_v6_92_v6_93_ExactDP_DQN_Audit_and_Pipeline_Integration.md`.

## Latest engineering checkpoint — v7.11

The current development branch is `current/v6.2`. All registered comparator families have development-fixture direct-versus-spawn parity tests, including a CPU-only serializable DQN worker. The full test suite completed with 545 passed and 4 warnings. These are software/infrastructure checks, not scientific gate evidence or cross-method resource parity. See `current/v6.2/CURRENT_STATUS_v7_11.md` and the v7.09–v7.11 audit report.

## Latest active engineering checkpoints — v7.23–v7.25 (4 December 2026)

The active `current/v6.2` branch now has resumable per-file test diagnostics, a saved 100-file profile (613 individual passing tests), a static seed/experiment launcher discovery inventory, direct-adapter lifecycle validation, and development-only preflight for the isolated lifecycle runner. All 100 then-existing test files passed individually; the integrated all-in-one suite remains unverified. No confirmatory runs or scientific gate promotions. See `current/v6.2/CURRENT_STATUS_v7_25.md` and `current/v6.2/STATE_v7_25_CONTINUATION.md`.

## Latest active development checkpoint: v7.38

The active line remains `current/v6.2`. The v7.34–v7.38 engineering batch adds persisted phase-event traces, direct/spawn contract-boundary checks, whole-workspace launch-surface discovery, converted-work v3 artifact-manifest binding, and a nine-job cross-platform CI definition. See `current/v6.2/CURRENT_STATUS_v7_38.md`, `current/v6.2/STATE_v7_38_CONTINUATION.md`, and `current/v6.2/docs/AETHER_v7_34_to_v7_38_Engineering_Amendment.md`. All 730 tests passed in partitioned execution; one-process full-suite completion remains unverified in the current local environment. G0–G6 are unchanged and no confirmatory experiments or paper drafting occurred.

## Current active increment — v7.43 (5 December 2026)

The active `current/v6.2` line now includes v7.39–v7.43: portable phase-trace archives and aggregation identity checks; instrumentation-overhead and clock diagnostics; bounded source-to-code comparator fidelity classifications for BMPS, Dynamic VOC, IDS/V-IDS, KG and BAMCP; explicit objective/native-work conversion/wall-clock contracts; and a reproducibility-package readiness audit. The partitioned validation covered **742 tests** (633 ordinary tests, 108 process/spawn-sensitive tests, and one preserved Track B v4 claim audit), with zero failures and one existing scikit-learn convergence warning. This is engineering/test evidence only. The audit confirms the preregistration remains a draft, confirmatory seed/world manifests are absent, and independent review is outstanding. G0–G6 unchanged; no confirmatory runs, new seeds, tuning, gate promotions, or paper drafting. Read `current/v6.2/CURRENT_STATUS_v7_43.md`, `current/v6.2/STATE_v7_43_CONTINUATION.md`, and `current/v6.2/docs/AETHER_v7_39_to_v7_43_Engineering_Amendment.md`.

## Latest active checkpoint — v7.58 (5 December 2026)

The `current/v6.2` line adds source-anchored comparator reference cases, an independent BMPS Bernoulli metalevel DP oracle, IDS analytic checks, separate Gaussian KG equation validation, multi-case tiny BAMCP oracle comparisons, and a hash-bound external review handoff. Dynamic VOC and BAMCP claims remain deliberately restricted; G4 remains open and external review is not obtained. Test collection: 790; 57 directly relevant tests passed in isolated module runs. No single uninterrupted full-suite pass is claimed. See `current/v6.2/CURRENT_STATUS_v7_58.md` and `current/v6.2/docs/AETHER_v7_54_to_v7_58_Canonical_Reference_Expansion.md`.
