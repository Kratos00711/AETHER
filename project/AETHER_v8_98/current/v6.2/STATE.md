# AETHER v6 — Resume State

**Last updated:** 2026-12-04  
**Active increment:** v6.91 — BMPS hook-based full-protocol integration  
**Status:** development cycle active; no confirmatory run or gate promotion.

Read `CURRENT_STATUS_v6_91.md` and `STATE_v6_91_CONTINUATION.md` for the current checkpoint. BMPS now exposes injected episode/phase hooks and uses the v6.80 pipeline recorder; global patching is no longer required by the new adapter. Selected integration suite: 80 passed; full suite NOT RUN / NOT VERIFIED. All scientific gates remain unchanged.

**Last updated:** 2026-12-03  
**Active increment:** v6.78 — fail-closed comparator pipeline assembly  
**Status:** development cycle active; not preregistered/frozen; no confirmatory run.

## Current continuation summary

- **Current resume point: v6.78.** Read `CURRENT_STATUS_v6_78.md`, `STATE_v6_78_CONTINUATION.md`, and the v6.77/v6.78 reports under `docs/review/`.
- v6.77 found that 33 active experiment scripts do not directly import resource instrumentation modules; existing adapters do not establish complete per-comparator pipeline measurement.
- v6.78 adds a sequential `PipelineRecorder` and fail-closed pipeline assembly, phase chronology/overlap checks, required phase/provenance checks, unallocated wall residual reporting, and corrected DQN training phase labeling.
- Focused resource/instrumentation suite: 62 passed. Full integrated suite timed out at 300 seconds after approximately 64% progress and remains NOT VERIFIED. Existing experiment scripts are not yet wired into the new recorder.
- No benchmark-scale or confirmatory runs, no fresh seeds, and no gate promotion in v6.77/v6.78.

- v6.48 completed a five-fold grouped-by-world cross-validation reanalysis of verified v6.44 UCT checkpoints. It found additional held-out predictive information for oracle action mismatch, but the result is not an independent replication and uses privileged labels.
- v6.49 evaluated the same frozen v6.44 policies on fresh independent evaluation RNG streams using realized terminal rewards rather than oracle mismatch. It covered 9,216 run records, 36,864 candidate policies and 18,874,368 policy-evaluation episodes (512 per candidate policy).
- The v6.49 equal-weighted macro-average relative RMSE reduction was 1.12% (exploratory paired stratified world-bootstrap 95% interval [0.32%, 1.95%]). The result was heterogeneous across the 12 conditions; no universal condition-level benefit is established.
- v6.49 reuses v6.44 latent worlds and policies. It is a development-only construct-validity audit, not an independent world replication, confirmatory study, causal test, or deployment study.
- The v6.48 and v6.49 analyses are secondary analyses of the v6.44 development family. Do not tune exploration coefficients or promote gates from them.

## Current gate status

- G0: independent human mathematical/statistical review outstanding.
- G1: NOT PASSED.
- G2: OPEN / incomplete.
- G3: OPEN / not demonstrated.
- G4: OPEN / NOT PASSED; canonical baseline fidelity and matched tuning/runtime parity remain incomplete.
- G5: OPEN / incomplete.
- G6: NOT FROZEN. No confirmatory seed manifest has been generated.

## Integrity and preservation

- Historical P0–P11, Track A, Track B v4/v5 and all prior experiment results remain read-only.
- v6.44 checkpoint manifest and all 1,152 checkpoint hashes were verified before v6.48/v6.49 analysis.
- The v6.48 package manifest (1,467 files) and v6.48 workspace manifest (3,369 files) were verified before this increment with zero mismatches.
- v6.49 evaluation RNG streams: 1,536 distinct streams; zero overlap with the v6.44 search-seed ledger.
- No new UCT searches, confirmatory roots, or confirmatory seed manifest were generated in v6.49.
- The full integrated test suite remains NOT VERIFIED. Relevant UCT regression tests and compile checks are recorded in the v6.49 audit report.

## Next steps

1. Integrate `PipelineRecorder` into actual comparator execution paths, beginning with one role-specific benchmark panel at a time; wrap setup, tuning/training, validation, test, environment, scoring and logging where applicable.
2. Replace or isolate BMPS module-global monkeypatch instrumentation so it cannot be interfered with by uninstrumented concurrent calls.
3. Verify each integrated runner against independent wall-clock, CPU, memory and method-native counter measurements; retain unknown values as `None`.
4. Re-run focused and full software suites with a suitable runtime budget; do not label the full suite passed until a completed run produces a summary.
5. Keep G0–G6 unchanged until their scientific, review and protocol requirements are actually satisfied. Do not generate confirmatory seeds or run confirmatory experiments before authorization.

## Historical development log

## 1 December independent audit and repairs

- The v6 source was re-audited after reviewing the full project dossier and the user's Audit Phase Sync Review export.
- Corrected a serious VOC pilot information leak: prior means no longer expose latent leaf values; latent values are sampled from the prior and observations are generated around the fixed latent world.
- Vectorized the nested Monte Carlo Dynamic VOC calculation to make development sweeps tractable. Canonical reference-example validation and MC error calibration remain open.
- Separated true-world, planner, and observation RNG streams using domain-separated deterministic seeds.
- Corrected deadline queue result retrieval and changed the success smoke-test allowance to 15 seconds because cold `spawn` startup is part of the measured interval. This is not an H4 pass; short-deadline feasibility remains unresolved.
- Added corrected VOC development pilot on disjoint development roots 63009–63016. The old VOC pilot is retained but invalid for inference due to prior/latent leakage.
- Intermediate pre-v6.1 test suite: **39 passed** (run with `PYTHONPATH=src`). This is software validation only.
- SHA-256 manifest regenerated without a self-hash entry.
- No confirmatory roots generated or consumed; no historical P0–P11 / Track A / Track B v4/v5 source or results modified.


## v6.1 — BAMCP and PROBE source audit, 1 December 2026

A further source-level audit found a critical BAMCP tree-expansion defect: newly encountered nonterminal child states were rolled out but not registered in the UCT tree, so later simulations could not traverse them. Child nodes are now registered before rollout in both the main Arena BAMCP and delayed-commitment prototype. Diagnostics expose expanded node count and explicit search depth; tests verify multi-level expansion.

The original PROBE action was dominated because it returned the same single Bernoulli observation as HARVEST, while HARVEST also paid a reward. v6.1 replaces PROBE with a paid three-trial diagnostic batch. The exact DP now uses the Beta-Binomial predictive distribution; BAMCP and true-world evaluation use the corresponding batch observation semantics and separate random streams.

Corrected G1 development pilot: H=8, K=4, Beta(2,2), probe batch=3, depth-2 expectimax, BAMCP 1,024 simulations, exploration=1.4, 32 paired roots 83001–83032. Mean returns: B1=1.0125, depth-2 expectimax=4.06875, BAMCP=3.8175. BAMCP-minus-depth-2 mean=-0.25125, percentile paired bootstrap 95% interval [-0.931875, 0.445] (8 positive, 12 tied, 12 negative roots). BAMCP-minus-B1 mean=+2.805. A separate 8-root, 4,096-simulation diagnostic had mean difference -1.0875. **G1 remains not passed.**

All pre-repair BAMCP pilots are retained but cannot support faithful-BAMCP claims; all pre-batch PROBE pilots are historical and cannot support information-acquisition claims. Seed families are recorded as development-only. No confirmatory roots generated or consumed.

Latest complete test suite: **53 passed** with `PYTHONPATH=src`. This is software validation only, not evidence of algorithmic superiority or canonical baseline fidelity.

## v6.2 update — 1 December 2026

- Latest development copy: v6.2.
- Latest test suite: 56 passed.
- VOC now handles arbitrary root-group counts.
- Estimator API documents independent evaluation-world sampling and validates inputs.
- 24-instance exact-DP/BAMCP diagnostic: exact-optimal root action fraction 79.17% at 128 simulations and 91.67% at 512/2,048/8,192; two residual suboptimal cases remain. G1 remains not passed.
- See `CURRENT_STATUS_v6_2.md` and `docs/Audit_Repair_Addendum_v6_2_2026-12-01.md`.
\n\n## v6.3 — numerical validation hardening\n\n- Added finite-value and malformed-sequence validation to the regret decomposition and reference-error bounds.\n- Added regression tests for NaN, infinity, empty values, NumPy arrays and valid finite bounds.\n- Full suite: **69 passed** (`PYTHONPATH=src python -m pytest -q`, 24.07 s).\n- Scientific gate status unchanged; no confirmatory seeds or runs.\n- See `CURRENT_STATUS_v6_3.md` and `docs/Audit_Repair_Addendum_v6_3_2026-12-01.md`.\n

## G2 finite-world calibration — 1 December 2026

- Added a reproducible finite latent-world calibration script and recorded development output.
- Unique-best case: 2,000 replicates per n (32 through 2,048); tied-best case: 3,000 replicates per n (32 through 1,024).
- Found the expected finite-sample opposite-signed bias in plug-in EVPI and R_comp due to the shared estimated max-mean Bayes reference. At exact ties, small-sample bias is larger and the unique-best influence-function interval is not generally justified.
- The total-regret estimator remained much less biased in these finite-world diagnostics; sample-wise closure is algebraic and does not establish component calibration.
- G2 remains OPEN. Next: develop and validate tie-robust confidence intervals / bias-aware component estimates, then extend to sequential posterior states.
- Added a property test for sample-wise decomposition closure.
- Latest full suite: **74 passed**; compileall passed.


## v6.4 continuation update — 1 December 2026

1. G2: added `src/aether_v6/g2_intervals.py`, which forms simultaneous Hoeffding action-mean bounds and conservative EVPI/R_comp intervals valid at ties under known bounded support and iid independent evaluation rows. R_total uses paired per-world regret. Caller must ensure selected actions are independent of evaluation rows.
2. G2: reproducible 1,000-replicate coverage diagnostic in `experiments/g2_tie_robust_interval_calibration_v6_4.py`; empirical coverage 99.6%-100% across unique/tied finite-world tests, with wide intervals. This is development evidence only; sequential-state/nested-MC calibration remains open.
3. BMPS: source audit found and fixed incorrect positive-part clipping in multi-option VPI; canonical expression is E[max_i theta_i] - max_i E[theta_i]. Added closed-form U(0,1) two-arm check (VPI=1/6). BMPS VOI1/VPI/VPI-sub feature checks now match Beta(1,1) closed forms at k=2..5; full paper-task replication and tuning parity remain outstanding.
4. Latest full suite: 81 passed. No confirmatory roots used.
5. Next: complete BMPS feature-equation audit and canonical k=2..5 validation; then Dynamic VOC numerical reference validation.


## v6.5 continuation update

- Audited BMPS multi-option VOI1, VPI, VPI-sub and exact-DP definitions against Callaway et al. (2018).
- Corrected VPI estimator from expected positive part to \(E[\max_i\theta_i]-\max_i E[\theta_i]\) in v6.4.
- v6.5 removed finite-sample VPI clipping, added raw Monte Carlo standard errors and quadrature checks for non-symmetric Beta posteriors with k=2..5.
- Latest full suite: 85 passed.
- BMPS is feature-level verified, not yet a full paper-scale replication. G4 remains open.
- Next: Static/Dynamic VOC deterministic reference checks and nested-MC convergence. Then finish BMPS h=25/cost-grid/BO split protocol.


### v6.5 — VOC follow-on

- Audited Static/Dynamic VOC against Sezener & Dayan (UAI 2020).
- Removed clipping of raw finite-sample VOC estimates.
- Added replicate-based MC uncertainty diagnostics and optional paper-style nonpositive-VOC stopping.
- Fixed-budget experiment behavior remains explicit and unchanged by default.
- Added source-level limitations and next checks in `docs/Static_Dynamic_VOC_Audit_v6_5.md`.
- Latest full suite after both BMPS and VOC changes: 89 passed.
- Next: build deterministic Gaussian reference cases and nested-MC convergence curves; then audit IDS/V-IDS/KG.

## v6.6 — IDS/V-IDS/KG audit (2026-12-01)

- Corrected V-IDS conditional reward mean: now uses P(A*=j, Y_a=1)/P(A*=j), not the sum over both reward outcomes.
- Added direct variance-information reconstruction tests, action-specificity and concentration checks.
- Added KG exhaustive one-step Bernoulli predictive-outcome and arm-permutation tests.
- Added four-case IDS/V-IDS Monte Carlo feature/objective convergence diagnostic with 500k-draw reference.
- Full test suite: 92 passed; compilation passed.
- G4 remains open; no confirmatory seeds generated.
- See `CURRENT_STATUS_v6_6.md` and `docs/IDS_VIDS_Fidelity_Audit_v6_6.md`.


## v6.7 — IDS/V-IDS mixture optimizer (2026-12-01)

- Replaced bounded numerical scalar minimization over each action pair with analytic evaluation of endpoints and the sole interior stationary point.
- Removed denominator flooring that masked zero-information behavior; ratio diagnostics now distinguish zero/zero from positive/zero.
- Added strict input validation and dense-grid edge/regression tests.
- Randomized 2,500-case optimizer stress test (k=2,3,4,5,8): max absolute objective discrepancy about 5.9e-11 vs independent pair enumeration.
- Full suite: 107 passed; compileall passed.
- G4 remains open; no confirmatory seeds generated.
- Resume from `CURRENT_STATUS_v6_7.md` and `docs/IDS_VIDS_Fidelity_Audit_v6_7.md`.

## v6.8
IDS/V-IDS posterior statistics checked against independent adaptive quadrature over an 8-state diagnostic grid (500k MC draws/state). Max absolute discrepancies: delta 0.0004481, mutual information 0.0007613, variance information 0.0003472, pstar 0.0012913. Full suite 110 passed. G4 remains open; no confirmatory seeds.


## v6.11 — independent high-precision IDS/V-IDS reference (2026-12-01)

- Added an mpmath arbitrary-precision tanh-sinh implementation independent of the SciPy logit quadrature path.
- Explicit certified domain is 2–5 arms and all Beta shapes >= 0.5; more singular cases are rejected rather than silently accepted.
- Cross-checked four posterior configurations at 40 decimal digits. Maximum absolute discrepancies: expected regret 1.67e-16; mutual information 5.78e-13; variance information 2.75e-13; pstar 2.22e-16.
- Full suite: 118 passed; compileall passed.
- This is finite-grid numerical cross-validation only. Highly singular <0.5 endpoint cases remain unresolved; G4 remains open.
- No confirmatory roots generated or consumed; historical evidence unchanged.
- Resume from `CURRENT_STATUS_v6_11.md`, then this file and `governance/GATE_LEDGER.md`.


## v6.12 — IDS/V-IDS singular endpoint investigation (2026-12-01)

- Relaxed the blanket Beta-shape >=0.5 restriction on the mpmath tanh-sinh reference; finite positive shapes are attempted, but normalization checks remain mandatory.
- A sub-0.5 two-arm case ([0.4,0.45]/[0.6,0.55]) passed precision doubling at 30/40 dps.
- Highly singular cases ([0.05,0.08]/[0.07,0.06] and symmetric three-arm shape 0.1) failed winner-probability normalization and are rejected. This establishes only a partial expansion of the tested domain.
- New high-precision test file: 8 passed. Full suite timed out during existing slow IDS quadrature/optimizer tests; full-suite status is NOT VERIFIED for v6.12.
- No confirmatory seeds generated; G4 remains open; historical evidence unchanged.
- Resume from `CURRENT_STATUS_v6_12.md` and `docs/IDS_VIDS_Extreme_Endpoint_Investigation_v6_12.md`.


## v6.13 — test-runtime audit (2026-12-01)

- Vectorized the optimizer's independent 2,001-point dense pair grid; 13 optimizer tests pass in 0.06s.
- Reduced the VOC paired pilot unit test to a smoke test (2 roots, 1 step, 32 samples); 6 VOC tests pass in 0.35s. Accuracy/convergence evidence remains in separate diagnostics.
- Full aggregate suite still exceeded 300 seconds; v6.13 full-suite status NOT VERIFIED. Do not carry forward v6.11/v6.10 pass counts as current.
- No algorithm, benchmark, seed, or gate status changed.
- Next: isolate remaining aggregate test runtime; then resume G4 canonical baseline policy/task fidelity and matched tuning/runtime audit rather than extending endpoint work indefinitely.


## v6.14 — KG horizon applicability audit

- `kg_values` is an exact one-step KG index for independent Beta-Bernoulli arms. It is not exact finite-horizon multi-step planning.
- Independent exact two-step DP counterexample: alpha=[1,1,2], beta=[2,3,3]; one-step KG chooses arm 0, while the two-step DP chooses arm 1. This is consistent with the myopic canonical policy.
- Added strict posterior input validation and `tests/test_kg_horizon_v614.py`.
- Targeted KG tests: 11 passed; compileall passed.
- G4 remains open; no confirmatory seeds generated.
- Next: finish aggregate test-runner profiling, then BMPS and Dynamic VOC canonical paper-scale protocols / tuning parity.


## v6.15 — BMPS horizon-fidelity repair (2026-12-02)

- Canonical protocol: h total metalevel actions; final action must be STOP; max computations h-1 (Callaway et al. UAI 2018, Sections 4.1.1/4.2.1).
- Fixed `run_episode`, `run_bmps_multi_episode`, `run_meta_episode`, and `exact_meta_dp`; added positive-integer horizon validation and explicit DP horizon metadata.
- Set `tune_bmps_multi_bo` default horizon to 25, but its BO budget is still not paper-faithful.
- Targeted BMPS tests: 16 passed in 1.07s. `python -m compileall -q src tests` passed. Full pytest exceeded 300 seconds at ~52%; NOT VERIFIED.
- G4 remains OPEN / NOT PASSED; G0 awaiting human review, G1 not passed, G2/G3/G5 open, G6 not frozen. No confirmatory seeds.
- Next: complete the BMPS paper protocol and tuning/evaluation separation, then Dynamic VOC reference validation and matched-budget G4 panels.

## v6.16 — BMPS paper-protocol harness

Added `src/aether_v6/bmps_protocol.py` with train/selection/test separation and paper-reported episode budgets. Episode stochasticity is domain-separated across latent worlds, object-level outcomes, and feature-MC streams. Targeted BMPS suite 19 passed; reduced smoke run confirms disjoint partitions. Full suite timed out at 300 seconds around 52% and remains NOT VERIFIED. See `docs/BMPS_Paper_Protocol_Audit_v6_16.md`. G4 remains open; no confirmatory seeds.


## v6.17 — Static/Dynamic VOC quadrature reference (2026-12-02)

- Added an independent adaptive quadrature reference for one-step VOC on independent-Gaussian deterministic root-group trees.
- Dynamic VOC uses a CDF-product integral for conditional expected maxima and adaptive outer integration over the posterior mean, split at the max crossing.
- Targeted VOC suite: 15 passed. Reference tolerance stability and three nested-MC comparisons recorded.
- One near-zero case retained a negative finite-MC mean (1.29 replicate SE below positive deterministic reference); no clipping.
- Scope is a restricted special case only, not full MCTS/search-graph replication.
- G4 remains open; no gate promotion or confirmatory seeds. Full integrated suite not verified.


## v6.18 — Static/Dynamic VOC policy and stopping audit (2026-12-02)

- Corrected pilot terminal action selection to follow each method's own value function: Static uses phi; Dynamic uses psi. A common posterior-expected-max sensitivity result is reported separately.
- Added deterministic example where static and dynamic terminal choices differ.
- Source-checked Sezener & Dayan stopping semantics: stop iff every candidate VOC is zero. The old nonpositive-MC threshold is retained only as a labelled noisy development heuristic. Exact all-zero check requires deterministic quadrature in the restricted Gaussian model.
- Runner now reports actual computation counts, budget exhaustion, stop rule/backend and stop score.
- Targeted VOC tests: 21 passed; compileall passed. Aggregate suite collected 150 tests but timed out at 300s after 86 tests reported progress; NOT VERIFIED.
- G4 remains OPEN / NOT PASSED; no confirmatory seeds generated.
- Resume: `CURRENT_STATUS_v6_18.md`, `docs/Static_Dynamic_VOC_Policy_Audit_v6_18.md`, and `results/dev/voc_terminal_policy_audit_v6_18.json`.


## v6.19 — VOC comparator identity audit (2026-12-02)

- The former VOC pilot method label `uct` overstated the implementation. The code was group-level UCB followed by leaf-level posterior-mean/UCB selection, without persistent child-state UCT trees, general transition/observation expansion, or rollout closure.
- New pilot label: `hierarchical_ucb`. `run_hierarchical_ucb` is the explicit API. `run_uct` remains a deprecated compatibility alias that emits `DeprecationWarning`. Historical results are not relabelled in place.
- This custom heuristic is excluded from canonical UCT/MCTS claims and G4 acceptance. A true UCT MCTS implementation requires a general search-state model, persistent child trees, expansion, rollout, backup and matched simulation/wall-clock accounting.
- Targeted VOC tests: 24 passed in 11.65s; `python -m compileall -q src tests` passed. Full integrated suite was not run to completion in this increment and remains NOT VERIFIED.
- G0 awaiting independent review; G1 not passed; G2–G5 open/incomplete; G6 not frozen. No confirmatory seeds generated.
- Resume from `CURRENT_STATUS_v6_19.md`, `docs/Static_Dynamic_VOC_Policy_Audit_v6_18.md`, and `docs/Baseline_Fidelity_Register.md`.

## v6.20 — finite-MDP UCT reference (2026-12-02)

- Added generic finite-horizon UCT for explicit finite-state MDPs in `src/aether_v6/uct_mcts.py`: persistent `(state, remaining_horizon)` nodes, UCB1 action selection, stochastic transition sampling, child expansion, random rollout closure and discounted return backup.
- Added `exact_finite_horizon_value` as a Bellman oracle for tractable toy MDPs.
- Toy stochastic tree tests verify exact-DP optimum, UCT root accounting, persistent expansion, seeded reproducibility and input validation. Targeted UCT tests: 5 passed; combined UCT + VOC identity + VOC unit tests: 16 passed in 1.66s; compileall passed.
- Important limitation: generic finite-MDP UCT is not a canonical reproduction of Sezener & Dayan's continuous-observation Gaussian metareasoning UCT. It is labelled `finite_mdp_uct_reference` and excluded from G4 canonical acceptance. The older `hierarchical_ucb` remains development-only.
- Full integrated suite not run to completion; status NOT VERIFIED. G0 awaits independent review; G1 not passed; G2–G5 open/incomplete; G6 not frozen. No confirmatory seeds generated.
- Resume from `CURRENT_STATUS_v6_20.md`, `docs/UCT_MCTS_Reference_Implementation_v6_20.md`, and `docs/Baseline_Fidelity_Register.md`.

## v6.21 continuation — 2 December 2026

- Active development line advanced to v6.21; historical packages/evidence remain preserved.
- Added exact multivariate Gaussian posterior update for linear observations, including correlated covariance, predictive moments and continuous observation sampling.
- Generic finite-MDP UCT accepts optional continuous `sample_transition`; exact Bellman oracle remains finite-outcome only.
- Targeted posterior + UCT tests: 14 passed; compileall passed. Full integrated suite not run to completion in this increment.
- This is a posterior/update and interface foundation only. Sezener–Dayan partial-search-graph semantics, rollout returns, computation-selection policy and canonical benchmark are not yet reproduced. G4 remains open; no confirmatory seeds.
- Next: derive and implement the paper-specific correlated-Gaussian bandit-tree state/rollout model; validate analytic posterior and root values before connecting to UCT.

## v6.22 — Gaussian metareasoning MDP integration (2026-12-02)

- Added a restricted Gaussian metareasoning MDP connecting v6.21's correlated linear-Gaussian posterior updates to v6.20's continuous-transition UCT interface.
- Computation actions are fixed linear measurements with known positive noise; computation rewards are zero; terminal reward is max posterior arm mean.
- Posterior states use immutable exact float tuples (no quantization); continuous observations remain continuous.
- Targeted posterior + metareasoning MDP + UCT tests: 19 passed in 4.58s. Horizon-one UCT values checked against an independent 500,000-draw Gaussian reference.
- This remains a restricted development model, not canonical Sezener–Dayan partial-search-graph MCTS. Generic random rollout remains; paper-specific graph semantics, computation actions, rollout policy, benchmark reproduction and matched runtime/tuning are outstanding.
- Full integrated suite NOT VERIFIED. No gate changed; no confirmatory seeds generated; historical evidence unchanged.
- Resume from `CURRENT_STATUS_v6_22.md` and `docs/Gaussian_Metareasoning_MDP_v6_22.md`.

## v6.27 — UCT rollout dependence and likelihood audit (2026-12-02)

- Added dependence/drift diagnostics: autocorrelation, approximate ESS, naive IID SE, batch-means SE, first/last batch drift, trend, skewness and excess kurtosis.
- Audited depths 3–5 under correlated Gaussian and uncorrelated Uniform reward models; one fixed latent environment per condition, eight independent UCT seeds, 2,048 samples per seed.
- Material finite-budget bias appeared at depths 4/5 despite often modest lag-1 autocorrelation. Batch-means SE exceeded naive IID SE in all six conditions. Descriptive interval hit rates were poor in multiple conditions; eight replicates are not formal coverage evidence.
- UCT return mean bias cannot be repaired by merely inflating Gaussian likelihood variance. Gaussian posterior uncertainty remains uncalibrated for these adaptive rollout returns.
- Targeted regression group: 51 passed in 12.70s; compileall passed. Full integrated suite NOT VERIFIED. No gate promotion; G4 OPEN / NOT PASSED; no confirmatory seeds.
- Next: decompose transition/reward/policy/adaptation effects; compare persistent adaptive UCT with frozen-policy and oracle continuation controls; broaden environment/leaf/parameter coverage before posterior calibration.
- See `docs/UCT_Rollout_Dependence_Audit_v6_27.md` and `results/dev/uct_rollout_dependence_audit_v6_27.json`.


## v6.28 — controlled UCT rollout-error decomposition (2026-12-02)

- Added exact first-transition successor-value variance and oracle-optimal continuation controls with/without terminal observation noise.
- Evaluated depths 3/4, correlated Gaussian and uncorrelated Uniform, four independent latent environments per condition, every height-1 PST frontier state-action, 4,096 samples/control.
- Mean absolute persistent-UCT bias vs exact Q*: 0.00649/0.00315 (depth 3 correlated/uncorrelated) and 0.04731/0.00850 (depth 4). Oracle Monte Carlo gaps: 0.00580/0.00026 and 0.01112/0.00029. Oracle is privileged (uses evaluation-world latent means), not a fair baseline.
- This does not yet isolate UCT adaptation from policy randomness. Next: disjoint-training frozen-policy control vs adaptive UCT and oracle, held-out evaluation worlds.
- Targeted tests: 13 passed. Full integrated suite NOT VERIFIED. G4 remains OPEN / NOT PASSED; no confirmatory seeds or gate promotion.
- See `docs/UCT_Rollout_Error_Decomposition_v6_28.md`, `results/dev/uct_rollout_error_decomposition_v6_28.json`, and root `CURRENT_STATUS_v6_28.md`.

## v6.29 — disjoint-world frozen-policy transfer audit (2026-12-02)

- Added a fixed state-wise majority continuation policy trained from 64 independent training worlds using exact training-world optimal-action labels, then evaluated on 16 disjoint held-out worlds per condition.
- Compared noise-free frozen-policy continuation value, persistent adaptive UCT, and a privileged evaluation-world oracle over every height-1 PST frontier state-action; 2,048 samples/method/candidate.
- Mean absolute bias vs exact Q*: correlated Gaussian depth 3 frozen 0.15904 vs adaptive UCT 0.02199; depth 4 frozen 0.44103 vs adaptive UCT 0.04980. Uncorrelated Uniform depth 3 frozen 0.00968 vs UCT 0.00413; depth 4 frozen 0.01293 vs UCT 0.00671. Oracle gaps remain small but oracle is privileged.
- Negative transfer finding: a single cross-world majority policy does not capture instance-specific latent arm configurations. Training labels themselves are privileged; only one training-policy replicate was completed, so this remains a development pilot.
- This does not causally isolate UCT adaptation or validate the Gaussian likelihood. Next: same-latent-world training/evaluation split with independent RNG streams, frozen after training observations.
- Targeted tests: 19 passed. Full integrated suite NOT VERIFIED. G4 remains OPEN / NOT PASSED; no confirmatory seeds or gate promotion.
- See `docs/Frozen_Policy_Transfer_Audit_v6_29.md` and `results/dev/frozen_policy_transfer_v6_29.json`.

## v6.30 — same-world frozen-policy audit (2026-12-02)

- Added noisy-observation training of a frozen policy within each latent evaluation world, using independent training and evaluation RNG streams.
- 12 worlds/condition, 4 policy replicates/world, 64 noisy observations/arm, 1,024 evaluation samples per method/candidate, all height-1 frontier state-actions.
- Mean absolute noise-free bias, depth 3/4: same-world frozen 0.01246/0.01704 (correlated Gaussian), 0.00115/0.00127 (uncorrelated Uniform); adaptive UCT 0.03008/0.06197 and 0.00454/0.00673. Privileged oracle values are diagnostic only.
- Important caveat: frozen policy receives direct observations from every arm and is not matched to UCT's information/computation budget. This diagnoses the v6.29 transfer issue; it is not evidence of deployable superiority or calibrated UCT likelihood.
- Targeted tests: 21 passed. Full integrated suite NOT VERIFIED. G4 remains OPEN / NOT PASSED; no confirmatory seeds.
- Next: budget-matched active-learning/frozen-policy controls, with policy regret and rollout-mean bias reported separately.

## v6.31 — budget-matched frozen-policy / UCT audit (2026-12-02)

Added exact-budget frozen continuation-policy training with balanced-random and policy-disagreement allocation, plus an audit comparing each frozen policy to persistent UCT under the same per-candidate count B of noisy terminal reward observations / UCT simulations. Policies are evaluated on disjoint streams and exact policy regret is separated from held-out rollout-mean bias. Development results show policy-disagreement often helps in correlated Gaussian conditions; UCT-extracted policy regret is materially larger in those conditions at the tested budget and exploration coefficient. This is not wall-clock parity: UCT incurs tree-management work and unvisited states use a declared LEFT fallback. Eight worlds per condition are insufficient for confirmatory claims. G4 remains OPEN / NOT PASSED; no posterior calibration claim or confirmatory seeds. See `CURRENT_STATUS_v6_31.md`, `docs/Budget_Matched_Frozen_Policy_UCT_Audit_v6_31.md`, and raw JSON under `results/dev/`.

## v6.32 continuation state

UCT policy extraction now reports visited/fallback state coverage and supports explicit LEFT, RIGHT, and seeded-random fallback. The depth-3/4 exploration audit found fallback choice had negligible aggregate effect because reachable states were almost always visited. Exploration coefficient changed policy regret, especially depth-4 correlated Gaussian (mean regret 0.13909 at c=0.5, 0.08515 at c=sqrt(2), 0.07237 at c=2). Six worlds per condition only; no tuning/holdout separation, no global coefficient claim. G4 remains OPEN / NOT PASSED; full suite NOT VERIFIED; no confirmatory seeds.

## v6.33 continuation state

- Active development line: v6.33; package path remains `current/v6.2/` for continuity.
- Completed tuning-only exploration selection and disjoint held-out evaluation. 8 tuning / 16 held-out environments per depth/model, 4 candidate leaves, 3 exploration coefficients, fixed LEFT fallback, 4 simulations per arm.
- Selected coefficient generalized to lowest held-out grid mean in 1/4 conditions only. Preserve the tuning-selected settings; do not choose post-hoc held-out winners.
- Targeted tests 33 passed; compileall passed. Full suite NOT VERIFIED.
- G4 OPEN / NOT PASSED; no posterior calibration or canonical UCT fidelity claim. No confirmatory seeds.
- Next: fresh independent environment split and primitive-cost accounting; define acceptance criteria and power before confirmatory experiments.


## v6.34 update — independent-seed frozen-parameter replication (2026-12-02)

- Copied v6.33 tuning-selected exploration coefficients unchanged into a fresh seed range; no v6.34 retuning.
- Evaluated 24 independent latent worlds per depth/reward-model condition, four height-1 candidate state-actions, and the full three-value exploration grid.
- The v6.33 frozen choice was not the lowest fresh-split grid mean in any of four conditions. This is a development-scale warning about tuning instability, not a confirmatory generalization result.
- Added cost ledger: rollout sample count, actual UCT simulations, terminal-first-transition bypasses, node counts, fallback fraction and wall time. Wall time is machine-dependent; node count is not byte-accurate memory.
- Targeted tests: 16 passed; compileall passed. Full integrated suite NOT VERIFIED.
- G4 remains OPEN / NOT PASSED; rollout mean / Gaussian likelihood calibration unresolved. No confirmatory seeds generated.
- Next: predeclare a larger development variance-decomposition study; do not retune on v6.34 results.


## v6.35 update — nested policy variance decomposition (2026-12-02)

- 24 latent worlds × 4 independent search streams per world/coefficient/candidate; depths 3/4, correlated Gaussian and uncorrelated Uniform, c={0.5, sqrt(2), 2.0}.
- 4,608 candidate rows and 1,152 world/replicate aggregates. Pairwise extracted-policy disagreement across independent streams was 0.255–0.495 across cells.
- c=2.0 had lowest descriptive mean regret in three of four cells; sqrt(2) in uncorrelated Uniform depth 4. No retuning or parameter selection.
- Nested variance components are noisy with four replicates; a clipped zero between-world component is not evidence of no true world heterogeneity.
- Targeted tests 26 passed; compileall passed; full integrated suite NOT VERIFIED. G4 OPEN / NOT PASSED; no confirmatory seeds.
- Next: more nested replicates and predeclared hierarchical bootstrap; preserve current coefficients and do not tune on v6.35 outcomes.

## v6.36 current development state

Latest increment is a hierarchical bootstrap reanalysis of v6.35 only; it does not create new evidence. Results and limitations are documented in `docs/UCT_Hierarchical_Bootstrap_Audit_v6_36.md`. Do not retune exploration coefficients from v6.35/v6.36. Next work should predeclare a larger nested development design and its precision rationale. Historical evidence remains immutable; active line remains v6.

## v6.37 update — larger nested precision audit (2026-12-02)

- Expanded development design to 48 independent latent worlds × 8 independent UCT search streams per world/coefficient/candidate; frozen c grid `{0.5, sqrt(2), 2.0}` and LEFT fallback unchanged.
- Ran depth 3/4 × correlated Gaussian/uncorrelated Uniform, all four height-1 candidate state-actions; 18,432 candidate rows and 4,608 world/replicate aggregates.
- Added 5,000-draw world-cluster bootstrap for means and paired-world coefficient contrasts. Correlated-Gaussian regret lower at c=2.0 in both depths; Uniform contrasts remain uncertain. No retuning.
- Policy disagreement remains material: correlated Gaussian 24.4–33.7%; Uniform 46.9–48.4%.
- Precision rationale targeted ~0.013 normal-approx half-width using v6.35 worst observed world SD; actual worst v6.37 half-width ~0.01335.
- Limitation: policy maps were not serialized, so world-level regret/disagreement correlation unavailable. Do not infer causality.
- Targeted tests and compileall only; full integrated suite NOT VERIFIED. G4 OPEN / NOT PASSED; no confirmatory seeds.

## v6.38 continuation state

Latest active increment: policy observability audit. The v6.37 deterministic seed design was replayed unchanged; all policy maps are now serialized in `results/dev/uct_policy_observability_audit_v6_38.json`. Read `docs/UCT_Policy_Observability_Audit_v6_38.md` before continuing. Key caveats: associations are heterogeneous and noncausal; intervals are unadjusted; replay is not an independent replication. Next useful work: verify exact state coverage semantics, conduct coverage-aware disagreement decomposition, add rank/robust association sensitivity, and predefine a genuinely new independent development split. Do not tune c from these results. G4 remains OPEN / NOT PASSED; full integrated suite NOT VERIFIED; no confirmatory seeds.

## v6.39 continuation state

- Reused all 18,432 v6.38 policy maps and candidate records.
- Recomputed policy disagreement with explicit distinction between fallback-inclusive map representation and actual UCT state visitation.
- Added Pearson, Spearman and Kendall tau-b association sensitivity.
- Added 5,000 world-cluster bootstrap draws for Pearson and Spearman intervals.
- Added state-key-depth-specific disagreement analysis.
- Preserved the frozen exploration grid (0.5, sqrt(2), 2.0); no retuning.

## Main findings
- All serialized policy maps represent the full possible decision-state universe (100% map coverage), because explicit fallback actions are included.
- This is not equivalent to actual UCT visitation. Actual mean search coverage is 100% at depth 3 and approximately 99.66%–99.99% at depth 4; some individual depth-4 candidate runs visited only 5/6 states.
- v6.38 did not serialize per-state visited masks. Therefore visited-only policy disagreement cannot be reconstructed; v6.39 does not pretend otherwise.
- Robust associations remain heterogeneous. Strongest cells include depth-3 correlated Gaussian at c=0.5 (Pearson 0.450; Spearman 0.471) and c=sqrt(2) (Pearson 0.316; Spearman 0.293), plus depth-4 Uniform at c=sqrt(2) (Pearson 0.402; Spearman 0.409). Most other intervals include zero.
- No causal or universal claim is supported. The analysis is a seed replay, not independent replication; intervals are unadjusted.

## Validation
- 19 targeted tests passed in 1.51 seconds.
- Python compilation to be checked in package validation.
- 12 association cells, 12 coverage cells, 18 state-depth cells.
- 5,000 world bootstrap draws per Pearson/Spearman association.
- Full integrated test suite: NOT VERIFIED.

## v6.41 continuation state

- Reused v6.40's full candidate records and 18,432 policy maps; no new UCT runs.
- Constructed each run's leave-one-run-out common-visited disagreement against the other seven search streams, averaging across four candidate leaves.
- Aggregated per-run exact policy regret across the same four leaves.
- Removed world-level means from both variables to estimate within-world run-level association.
- 5,000 world-cluster bootstrap draws per condition retain all eight run records within each sampled world.
- All 12 condition-level fixed-effect Pearson associations are positive (0.365–0.753), with exploratory cluster-bootstrap intervals above zero. Spearman sensitivity is positive in all conditions.
- Important caveats: deterministic reanalysis of v6.40, not independent replication; only eight search runs/world; within-world dependence; no multiplicity adjustment; association is observational and non-causal; disagreement uses the same policy maps as regret.
- Do not infer that disagreement causes regret or that reducing disagreement improves performance. Do not retune the exploration grid.
- Next: preregister an independent development replication with more worlds and runs; add predeclared operation/node/coverage/runtime covariates to test incremental predictive value. G4 OPEN / NOT PASSED; full integrated suite NOT VERIFIED; no confirmatory seeds.

## v6.43 continuity and precision planning update

Last verified experiment artifacts are v6.41. The supplied v6.42 ZIP is stale (internal workspace stops at v6.38 and lacks v6.39–v6.42 source/results); the conversational v6.42 numerical report is UNVERIFIED and excluded from evidence. See `docs/Release_Continuity_and_v6_42_Integrity_Audit_v6_43.md`.

A pilot-based world-cluster resampling plan from verified v6.41 raw data recommends 96 worlds per depth×reward stratum and eight UCT runs per world per frozen coefficient, if the target is a maximum projected 95% correlation interval half-width of 0.07 in every condition. This is not formal power or a guarantee. Proposed scale: 384 unique worlds, 9,216 UCT runs, 36,864 candidate records. No seeds generated yet; protocol review required first.

## v6.44 continuation state

- Latest verified increment: checkpointed fresh-seed effort-adjusted UCT replication; see `CURRENT_STATUS_v6_44.md` and `docs/UCT_Effort_Adjusted_Independent_Replication_v6_44.md`.
- Full design: 96 independent worlds per depth×reward stratum; 384 unique worlds; 8 replicates/world/coefficient; frozen c grid `{0.5, sqrt(2), 2.0}`; 1,152 checkpoint units; 36,864 candidate-level searches/policy maps; 9,216 run bundles.
- Checkpoint units are atomically written, SHA-256 verified and idempotent. Manifest is complete only after all units verified. Seed ledger: `results/dev/uct_v6_44_seed_ledger.json`.
- All 12 within-world effort-adjusted disagreement coefficients are positive with exploratory 95% world-cluster bootstrap intervals excluding zero. Controls: tree-node count and sampling wall time. Actual tree simulations have no within-world replicate variation; visitation coverage is near-ceiling and not a stable common covariate across all cells, so these are reported descriptively.
- This is observational development evidence, not causal or confirmatory. Do not infer reducing disagreement will reduce regret; do not select a coefficient from this result.
- Targeted tests: 49 passed; compileall passed; full integrated suite NOT VERIFIED.
- G0 review outstanding; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 not frozen. No confirmatory seeds generated.


## v6.47 continuation update — oracle-grounded action quality

- Reopened all 1,152 v6.44 checkpoints and verified SHA-256; reconstructed 36,864 candidate records, 36,864 policy maps and 9,216 run-level records.
- Derived exact continuation action labels from each latent environment by dynamic programming.
- Added visited-state oracle mismatch, occupancy-weighted mismatch, and local Bellman-gap decomposition. The weighted Bellman gaps reproduce exact policy regret with maximum absolute error 8.33e-16.
- Within-world effort-adjusted peer disagreement predicts oracle action mismatch positively in all 12 exploratory cells; oracle mismatch also predicts exact regret. These are associations on the same policy maps, not independent causal evidence.
- No new searches, seeds, parameter tuning or gate promotion. v6.44 remains the last fresh-seed experiment; v6.45–v6.47 are reanalyses.
- Targeted tests: 16 passed; compileall passed. Full integrated suite NOT VERIFIED.
- Next: external human statistical review; preregister a fresh-seed confirmatory protocol. If causal claims are desired, design a randomized intervention on disagreement/search allocation.

## v6.51 continuation update — independent review readiness and red-team audit (2026-12-03)

- Reopened the complete v6.50 workspace and verified ZIP CRC integrity.
- Verified the v6.50 workspace manifest (3,387/3,387) and active-package manifest (1,480/1,480), with zero mismatches before changes.
- Re-inspected the v6.49 experiment source, 512-episode final result, 128-episode pilot and audit report.
- Confirmed v6.49 remains development-only: it reuses v6.44 latent worlds and frozen policies; its macro predictive lift is approximately 1.119%, and its bootstrap interval is conditional on fitted CV models.
- Added RT-01: bootstrap duplicates of the same source world must remain in one fold to prevent train/test leakage.
- Added RT-02: persist episode-level rewards or validated paired sufficient statistics to quantify evaluation MC uncertainty while preserving common-random-number pairing.
- Clarified the candidate leaf/context modelling choice, 48 context-cell comparisons, primary macro estimand and claim boundary as a review candidate only.
- Required full eight-search compute/latency/memory/coordination accounting and an equal-resource comparator for any operational-value claim.
- Prepared independent review packet, reviewer response template and red-team register.
- Added targeted v6.51 regression tests. No new worlds, UCT searches, evaluation episodes, confirmatory seeds or seed manifests were generated. No historical result was modified.
- Gate state unchanged: G0 OPEN; G1 NOT PASSED; G2 OPEN; G3 OPEN; G4 OPEN / NOT PASSED; G5 OPEN; G6 NOT FROZEN.

### Resume instruction

The next action is to obtain actual written independent statistical/methodological review using `docs/review/AETHER_v6_51_Independent_Review_Packet.md`. Record the real reviewer and comments; do not fabricate review feedback. Resolve blocking comments with `docs/review/AETHER_v6_51_Reviewer_Response_Template.md`. Do not generate fresh development or confirmatory seeds before the applicable gate requirements authorize them.

## Latest active continuation — v6.80 (2026-12-03)

See `CURRENT_STATUS_v6_80.md`, `STATE_v6_80_CONTINUATION.md`, and `docs/review/AETHER_v6_80_Canonical_Comparator_Pipeline_Runner.md`. The shared callback-based pipeline runner is implemented; production family-specific benchmark orchestration is still outstanding. Focused resource/pipeline suite: 74 passed. Full suite timed out at ~47% after 600 seconds and is NOT VERIFIED. No benchmark-scale/confirmatory runs, new seeds or gate promotions.
