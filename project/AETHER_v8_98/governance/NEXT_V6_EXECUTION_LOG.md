# v6 execution log

## 2026-12-01 — workspace integration

- Established v6.2 as active branch, per user instruction.
- Added the original P0–P11 + Track A v3 repository as preserved historical source.
- Added the combined Track A/Track B release, including the frozen Track B v4 archive and confirmatory execution materials.
- Added the separate Track B G1–G4 development/audit repository.
- Preserved exact uploaded ZIP snapshots.
- Reproduced tests: main P0–P11 = 206 passed; Track B G1–G4 = 47 passed; v6.2 = 56 passed.
- Corrected v6 test invocation documentation: `PYTHONPATH=src` is required from v6 root.
- No historical source files, historical results, frozen seeds or thresholds were edited.
- No v6 confirmatory seeds were generated; no confirmatory run was started.

## Next change-control requirement

Each future v6.x change must record: source commit/hash, changed files, reason, tests, baseline fidelity implications, experiment/seed impact, whether any prior pilot becomes invalid, and the exact gate whose evidence changes. Keep a separate `results/dev/` and never place development outputs in confirmatory directories.


## 2026-12-01 — v6.3 source hardening

- Created `current/v6.3/` as the active continuation; retained `current/v6.2/` unchanged.
- Fixed non-finite numeric input handling in the regret decomposition and reference-error bound functions.
- Added NaN/infinity regression tests.
- v6.3 tests: 58 passed; compileall passed.
- Added source-level audit identifying finite-sample max-operator bias, BAMCP backup/convergence checks, VOC nested-MC calibration, UCT fidelity caveat, prototype router status and allocator fairness limitations.
- No confirmatory seeds or runs. G0–G6 status unchanged.


## 2026-12-01 — v6.3 continuation

- Reopened and independently executed the complete current v6 test suite from the integrated workspace.
- Important environment detail: direct `pytest` from package root fails import collection unless `PYTHONPATH=src`; the canonical `run_tests.sh` sets this correctly and passed.
- Hardened regret decomposition against NaN/infinite oracle values, empty/non-finite policy value sequences and invalid reference-error bounds.
- Added `test_decomposition_validation_v63.py`.
- Verified `bash run_tests.sh`: **69 passed**, compileall passed (29.43 s).
- No research acceptance threshold, benchmark, historical result, frozen Track B result, or seed ledger was modified.
- G0–G6 remain as recorded in the gate ledger; no confirmatory work was run.


## 2026-12-01 — G2 finite-world calibration

- Ran exact finite latent-world calibration for unique-best and tied-best cases using independent evaluation worlds and independently sampled policy actions.
- Recorded opposite-signed finite-sample plug-in component bias: EVPI downward and R_comp upward, caused by estimating the shared max-mean Bayes reference. Bias is material at small n and at ties.
- Demonstrated that sample-wise algebraic closure does not validate component-level calibration.
- Flagged unique-best influence-function intervals as non-general at exact ties.
- Added reusable experiment script, raw JSON output, G2 findings note and closure property tests.
- Latest complete suite: **74 passed**; compileall passed.
- G2 remains open; no confirmatory seeds or protocol changes.

## v6.4 execution — 1 December 2026

### G2 tie-robust interval development
- Added bounded-iid Hoeffding intervals with Bonferroni simultaneous action-mean coverage; handles max-of-means without a unique-best-action assumption.
- Added 1,000-replicate coverage experiment for known unique-best and tied-best finite-world cases, n=32..256. Empirical coverage 99.6%-100%; widths are conservative. See current/v6.2/docs/G2_Calibration_Findings_v6_3.md and raw JSON.
- Important limitation: caller must guarantee independent evaluation rows and independent policy action sampling; known support bounds required. This is not full sequential-state or nested-MC calibration. G2 remains open.

### BMPS source-level correction
- Source audit identified a mathematical mismatch in multi-option VPI: `mean(max(max_i theta_i - current_best, 0))` was used instead of `E[max_i theta_i] - max_i E[theta_i]`. The former is an expected positive part and overstates canonical VPI.
- Corrected the estimator and added a two-independent-Uniform-arm closed-form regression (`VPI=1/6`) plus a same-draw formula test.
- This is a substantive baseline correction; do not treat prior BMPS results generated with the incorrect VPI as canonical. Retain them as historical development outputs and rerun after full feature audit.
- BMPS canonical k=2..5 evaluation, VOI1/VPI-sub audit, BO tuning parity and overhead validation remain outstanding.

Latest full suite: 80 passed; compileall passed. No confirmatory roots generated/consumed. Historical source archives untouched.
- Extended BMPS feature-level checks on symmetric Beta(1,1) arms for k=2..5: exact VOI1=1/12 per arm, VPI=k/(k+1)-1/2, VPI-sub=1/8. Automated tests cover these closed forms (Monte Carlo tolerance for VPI/VPI-sub). This does not yet reproduce the full published task suite or tuning protocol.
- Updated full suite: 81 passed.


## 2026-12-01 — v6.5 BMPS numerical fidelity hardening

- Reopened the v6.4 full integrated ZIP and reran the complete suite: 81 passed before changes.
- Compared the multi-option BMPS implementation against Callaway et al. (2018), especially Equations 2–5 and the Bernoulli metalevel probability model.
- Identified finite-sample VPI clipping as a positive-bias source near zero; removed clipping and exposed Monte Carlo standard errors.
- Added independent quadrature validation for non-symmetric Beta posterior cases at k=2..5.
- Added regression tests for negative raw finite-sample VPI and invalid sample counts.
- Full suite after changes: 85 passed.
- BMPS feature-level fidelity improved; full paper-scale horizon/cost grid and BO train/validation/test replication remain outstanding. G4 remains open.
- Next work: Static/Dynamic VOC reference-case and nested-MC convergence audit.


## 2026-12-01 — v6.5 Static/Dynamic VOC follow-on

- Compared the Gaussian deterministic-tree implementation to Sezener & Dayan (UAI 2020).
- Found and removed clipping of finite-sample VOC at zero.
- Added independent-replicate estimator uncertainty diagnostics for outer and nested dynamic Monte Carlo.
- Added optional nonpositive-VOC stopping; existing pilot remains fixed-budget by design.
- Added `docs/Static_Dynamic_VOC_Audit_v6_5.md` and regression tests.
- Combined full test suite after BMPS and VOC work: 89 passed.
- G4 remains open: full reference examples, nested-MC convergence and general-tree fidelity are still unverified.


## 2026-12-01 — v6.6 IDS/V-IDS/KG audit

- Source-level review found a V-IDS conditional-mean bug: summing both reward outcomes made the conditional mean equal to one. Replaced it with the conditional success probability `P(A*=j,Y_a=1)/P(A*=j)`.
- Added same-posterior-draw reconstruction tests, action-specificity/non-negativity, and near-certain-optimum checks.
- Added KG exhaustive enumeration tests for the two Bernoulli predictive outcomes and arm-permutation invariance.
- Added IDS/V-IDS feature and achieved-objective Monte Carlo convergence experiment: four Beta posterior states, 5k–50k sample levels, five repeated runs, independent 500k-draw reference.
- Symmetric posteriors have non-unique optimal mixtures; use achieved objective rather than mixture L1 as convergence criterion.
- Full suite: 94 passed; compileall passed. Non-fatal environment spreadsheet warmup warning observed.
- G4 remains open; no confirmatory seeds generated.
- Next: broaden IDS/V-IDS reference grid and audit KG's multi-step applicability, then complete BMPS and VOC paper-scale protocols.


## 2026-12-01 — v6.7 IDS/V-IDS mixture optimizer

- Replaced bounded scalar optimizer with analytic evaluation of each pair's endpoints and interior stationary point.
- Removed denominator floor and added explicit zero-information ratio handling.
- Added dense-grid pairwise tests, input validation, and 2,500-case randomized k=2..8 stress comparison.
- Max absolute objective discrepancy about 5.9e-11; full suite 107 passed, compileall passed.
- G4 remains open; no confirmatory seeds generated.
- Next: broader IDS/V-IDS posterior feature and policy validation; KG horizon audit.

## v6.8 — 2026-12-01

- Added independent adaptive quadrature reference for Beta-Bernoulli IDS/V-IDS posterior statistics.
- Added Uniform posterior feature tests and MC-vs-quadrature checks.
- 8-state 500k-draw diagnostic: max abs errors delta 4.481e-4, MI 7.613e-4, variance info 3.472e-4, pstar 1.291e-3.
- Full package tests: 111 passed.
- G4 remains open; confirmatory seed generation remains prohibited pending G0–G5.

## v6.9 — IDS/V-IDS extreme-shape and arm-scaling audit

- Added strict handling for unresolved QUADPACK integration warnings.
- Added extreme-shape and 2/3/4/5/8-arm MC-vs-quadrature experiment, machine-readable results, and tests.
- Validation: 112 tests passed; compileall passed.
- Limitation: two highly singular sub-unit Beta-shape cases rejected; endpoint-robust reference remains next task.
- Gate impact: G4 remains OPEN; no confirmatory seeds.

## v6.10 — 2026-12-01

Replaced direct endpoint integration in IDS/V-IDS Beta quadrature with logit-transformed adaptive integration and stable `logaddexp` log-density evaluation. Warnings / failed error certification are hard failures. Full suite 112 passed and compileall passed. Several small-shape two-arm cases accepted; very singular multi-arm and near-zero-shape cases still rejected. G4 remains open; no confirmatory seeds. Next: independent arbitrary-precision cross-check and supported-domain characterization.

## v6.11 — IDS/V-IDS arbitrary-precision cross-check (2026-12-01)

- Added independent mpmath tanh-sinh Beta-integral reference, separate from SciPy logit/QUADPACK implementation.
- Restricted its explicit supported domain to 2–5 arms with all Beta shapes >= 0.5; more singular inputs are rejected.
- Four cross-implementation cases at 40 dps: max abs discrepancies delta 1.67e-16, MI 5.78e-13, variance information 2.75e-13, pstar 2.22e-16.
- Full suite: 118 passed; compileall passed.
- This does not solve the sub-0.5 endpoint cases and does not close G4. G0–G6 status otherwise unchanged; no confirmatory seeds.
- Next: specialized endpoint treatment and broader independent validation, then canonical baseline policy/tuning/runtime parity.


## v6.12 — IDS/V-IDS singular endpoint investigation (2026-12-01)

- Removed the blanket Beta shape >=0.5 input restriction from the mpmath tanh-sinh reference; all finite positive shapes are attempted, with winner-probability normalization retained as a hard rejection check.
- Sub-0.5 two-arm case `[0.4,0.45] / [0.6,0.55]` passed 30/40 dps precision doubling.
- Highly singular `[0.05,0.08] / [0.07,0.06]` failed normalization (~0.9894 at 25 dps); symmetric three-arm shape-0.1 case also failed (~0.9988). Both are rejected, not accepted.
- New high-precision test file: 8 passed. Full suite timed out in existing long-running IDS quadrature/optimizer stress tests; v6.12 full-suite status is NOT VERIFIED.
- No gate promoted; G4 remains open; no confirmatory seeds generated.


## v6.13 — test-runtime audit (2026-12-01)

- Vectorized independent dense pair grid for IDS optimizer tests while preserving the 2,001 q grid.
- Reduced paired VOC pilot test to smoke-test scale; separate VOC reproducibility and multi-root tests remain.
- Targeted tests: optimizer 13 passed; VOC 6 passed. Aggregate full suite still times out at 300 seconds and is NOT VERIFIED.
- No research algorithms or evidence changed.
- Next: profile aggregate-suite runtime and then prioritize canonical G4 baseline fidelity, task applicability, tuning parity and matched wall-clock budgets.


## v6.14 — KG horizon applicability audit (2026-12-01)

- Reconciled the implemented KG index with the canonical one-step expected terminal-value improvement definition.
- Added an independent exact two-step finite-horizon DP counterexample where myopic KG and two-step optimal first actions differ. This is an expected horizon distinction, not a canonical KG failure.
- Hardened `kg_values` input validation for malformed and non-finite Beta posterior parameters.
- Targeted KG tests: 11 passed; compileall passed.
- G4 remains open; no confirmatory seeds generated.


## v6.15 — BMPS horizon-fidelity repair

- Finding: evaluators and exact DP previously permitted h computations plus implicit STOP; canonical paper specifies h total actions with final STOP, hence h-1 computations.
- Repair: all BMPS episode paths and exact DP now enforce h-1. Targeted BMPS suite 16 passed; compileall passed; aggregate suite timed out at 300s (~52%) and is NOT VERIFIED.
- G4 remains OPEN; no confirmatory seeds. Remaining: paper BO protocol, 5-best-vector selection on 5,000 episodes, 2,000 independent test episodes per condition, k=2..5, h=25, cost grid 1e-4..1e-1, and compute-overhead accounting.

## v6.16 — BMPS paper-protocol harness (2026-12-02)

- Added a staged BMPS protocol runner with paper-reported 10 x 1,000 training episodes, top-5 shortlist selection over 5,000 episodes per candidate, and 2,000 independent test episodes.
- Added strict train/selection/test seed partition audit and explicit development/non-confirmatory result classification.
- Separated latent-world, object-level outcome, and feature Monte Carlo RNG streams using SeedSequence children.
- Targeted BMPS tests: 19 passed in 0.94s; one non-fatal GP kernel convergence warning in tiny test.
- Reduced smoke run completed; no performance claim. Full suite timed out at 300s around 52% and remains NOT VERIFIED.
- BO optimizer exact source equivalence, full grid, exact-DP/blinkered comparisons, overhead parity and paired inference remain open. G4 remains OPEN; no confirmatory seeds generated.


## v6.17 — Static/Dynamic VOC quadrature reference (2026-12-02)

- Implemented independent CDF-product quadrature for expected maxima of independent Gaussian leaves, plus adaptive outer integration for one-step VOC.
- Dynamic outer integration splits at the root max crossing to handle the kink.
- Added 5 tests; complete targeted VOC test set: 15 passed in 11.81s.
- Added three 8-replicate nested-MC cross-checks and preserved raw negative near-zero MC mean.
- G4 remains open; full canonical MCTS setting and compute-budget parity are still missing. Full suite not verified; no confirmatory seeds.


## v6.18 — Static/Dynamic VOC policy audit (2026-12-02)

- Repair pilot terminal recommendation: Static phi vs Dynamic psi; add common expected-max sensitivity outputs.
- Clarify canonical stopping: all candidate VOC values zero; noisy nonpositive MC estimates are not equivalent. Keep legacy heuristic explicitly labelled.
- Add computation-count/budget-exhaustion diagnostics and deterministic terminal-rule counterexample.
- Targeted tests 21 passed; compileall passed; aggregate suite timed out at 300s (86/150 progress), NOT VERIFIED.
- Next: canonical Sezener-Dayan toy/example reproduction, correlated posterior/search graph, then matched compute/time policy comparisons.


## v6.19 — VOC comparator fidelity correction (2026-12-02)

- Source audit compared the restricted VOC pilot comparator with Sezener & Dayan (2020), Section 5 and Supplement Algorithm 1.
- Found the prior `uct` name was inaccurate: implementation is a two-level group/leaf UCB heuristic, without the paper's child-state UCT trees, expansion and rollout closure.
- Renamed new pilot output to `hierarchical_ucb`; retained deprecated compatibility alias `run_uct` with warning. Historical result files are preserved.
- Targeted VOC tests: 24 passed; compileall passed. Full suite remains NOT VERIFIED.
- No algorithm superiority or canonical UCT claim; G4 remains open; no confirmatory seeds.
- Next: implement a faithful UCT search-state baseline only after specifying the underlying transition/search graph, or keep it excluded from the restricted VOC benchmark.

## v6.20 — generic UCT reference implementation (2026-12-02)

Implemented persistent-tree UCT over explicit finite-horizon finite-state MDPs with UCB1, stochastic transition expansion, rollout closure and discounted backup. Added exact Bellman solver and a stochastic two-step toy reference. Combined targeted tests 16 passed; compileall passed. Strictly scoped as a generic reference, not a canonical reproduction of the continuous-observation Gaussian VOC comparator. Next: specify and validate source-specific metareasoning state/transition semantics, then matched budget/time evaluation. Full suite NOT VERIFIED; no gate promotion or confirmatory seeds.


## v6.21 — 2 December 2026

Implemented Gaussian posterior primitives and continuous-outcome sampler interface. Next task is paper-specific correlated-Gaussian bandit-tree state and rollout semantics with analytic checks.

## v6.22 — Gaussian metareasoning MDP integration (2026-12-02)

- Added `GaussianMetareasoningMDP` and immutable `GaussianBanditState` to connect exact correlated Gaussian posterior updates with continuous-transition UCT.
- Model: fixed finite menu of linear Gaussian measurements, zero computation reward, finite computation horizon, terminal value `max(posterior.mean)`.
- Exact tuple state identity; no lossy quantization. Continuous observation samples; no discretization.
- Targeted tests: 19 passed in 4.58s, including independent 500k-draw horizon-one UCT value reference. Compileall passed.
- Explicit limitation: generic random-rollout UCT over this restricted metareasoning MDP is not the full Sezener–Dayan partial-search-graph MCTS reproduction. No gate promotion; no confirmatory seeds. Full suite NOT VERIFIED.
- Next: source-derived partial-search-graph state/action semantics and a paper-aligned minimal example with independent exact computation-value checks.

## v6.23 — partial-search-tree value semantics (2026-12-02)

- Read Sezener & Dayan (2020) source Sections 2–6. Source specifies `Gamma_n(s_rho)` leaf state-actions, candidate computations as noisy evaluations `Q*_0(s,a)+epsilon`, joint Normal prior/posterior over leaf values, static `phi_n` (mean at leaves then recurse/max) and dynamic `psi_n` (joint latent draw then recurse/max then expectation). It uses UCT as a base sampler for leaf rollouts; the PST is height 4 for bandit-trees and height 2 for peg solitaire. The bandit-tree environment has LEFT/RIGHT transitions with .75 probability to the requested subtree and .25 to the other. Correlated bandit-tree experiment reports VOC(phi) only because VOC(psi) is expensive under stochastic transitions.
- Added `partial_search_graph.py`: finite deterministic PST representation; posterior-mean static evaluator; joint-Gaussian Monte Carlo dynamic evaluator with SEs; noisy leaf-return computation and posterior update; expected-post-one-computation static diagnostic.
- Added tests: paper's two-room/boxes Jensen distinction (`E[max(X1,X2)]=1/sqrt(pi)`); one-computation Proposition 1 sandwich; correlated posterior cross-leaf update; invalid inputs.
- Targeted result: 4 passed in 9.35s. Full integrated suite NOT VERIFIED in this increment. Compileall checked separately during packaging.
- Scope: deterministic finite PST only. No stochastic bandit-tree, VOC-greedy candidate policy, paper UCT rollout sampler, hyperparameter grid, or paper benchmark reproduction. G4 remains OPEN / NOT PASSED; no confirmatory seeds generated.
- Next: implement the paper's stochastic bandit-tree transitions and rollout-return model; validate exact expected root values and then implement VOC(phi) candidate selection for the multivariate Gaussian leaf posterior.

## v6.24 — stochastic bandit-tree environment (2026-12-02)

- Implemented the paper-reported stochastic binary bandit-tree transitions (requested child with p=.75, alternate with .25), depth 7 / 128 arms, both correlated and uncorrelated reward settings, noisy arm observations, and complete rollout sampling.
- Added exact bottom-up ground-truth root action values and objective simple regret for each fixed latent arm-mean instance.
- Explicitly documented RBF coordinate operationalization: binary path vectors, unit-amplitude squared-exponential kernel, ell=1. The paper appendix specifies scale=1 but not this coordinate convention; author-code equivalence is not claimed.
- Targeted bandit-tree tests: 13 passed. Combined bandit-tree/PST/Gaussian posterior/Gaussian MDP/UCT regression group: 36 passed in 13.80s. Compileall passed. Full suite attempted but exceeded the 300-second execution limit (partial progress only) / NOT VERIFIED.
- No method-policy comparison or tuning was run. No gate promotion; G4 remains OPEN / NOT PASSED. No confirmatory seeds generated.
- Next: stochastic transition expectation in PST values and independent VOC(phi_n) one-computation reference; then connect UCT as leaf rollout sampler. Do not implement VOC(psi_n) as a claimed paper benchmark method for this bandit-tree setting; paper states it was omitted due to computational expense.


## v6.25 — stochastic PST / VOC(phi) and noise-parameter audit (2026-12-02)

- Implemented stochastic transition expectation in static PST recursion and Definition 3 one-step VOC(phi) over correlated Gaussian leaf values. Candidate evaluations use common random numbers and return Monte Carlo SE; no clipping of negative finite-sample estimates.
- Built height-4 binary PST (32 frontier state-actions), and verified its static root action values against exact full-environment root Q* values when the frontier is populated with exact Q*(s,a) values (absolute tolerance 1e-12).
- Source notation audit: Appendix D N(0,0.1) and N(0,0.01) are treated as variances, not SDs. Updated active code; retained v6.24 outputs as historical, explicitly not valid under corrected parameter interpretation.
- Targeted tests 41 passed in 10.49s; compileall passed. Full suite attempted and timed out after 300s at about 57%; NOT VERIFIED.
- No policy benchmark/tuning run; no gate promotion; G4 remains OPEN / NOT PASSED; no confirmatory seeds.
- Next: implement Algorithm 1's per-successor UCT tree map, expansion and rollout-return sampling; validate rollout sample distributions against exact Q* on small trees before paper-grid evaluation.


## v6.26 — persistent UCT rollout integration (2026-12-02)

- Read the supplied Sezener & Dayan paper text, Section 5: UCT is a base-policy subroutine for drawing rollout samples from PST leaf nodes; paper explicitly acknowledges adaptive/non-stationary samples while treating them as IID in its Gaussian observation model.
- Added `PersistentUCT` with persistent `(state, remaining_horizon)` nodes and one cumulative rollout-return sample per call.
- Added `UCTLeafRolloutSampler`: sample the stochastic first transition for a PST leaf state-action, then run one simulation in a persistent UCT tree rooted at the successor state. Distinct successor states retain separate trees.
- Added explicit Gaussian posterior update with caller-supplied likelihood variance. No automatic assumption that terminal arm noise equals rollout-return likelihood variance.
- Development calibration: depth-3 uncorrelated tree; eight independent seeds x 2,000 samples. Exact Q*=0.465171; pooled mean 0.458970; mean absolute replicate bias 0.006300; max absolute replicate bias 0.010166. Mean rollout sample variance 0.057365 vs terminal noise variance 0.0025.
- Integration exposed a return-accounting bug in the new persistent single-simulation API: revisiting expanded children could return only terminal value, omitting rewards on the traversed path. Fixed to return the fully backed-up root-to-terminal sample and added regression coverage.
- Targeted test group: 33 passed in 10.54s; compileall passed. Full suite not run to completion and remains NOT VERIFIED.
- No paper-scale 128-arm experiment, tuning, or confirmatory seed generation. Historical evidence preserved. G4 remains OPEN / NOT PASSED.

## v6.27 — persistent UCT rollout dependence audit (2026-12-02)

- Added `rollout_diagnostics.py`: autocorrelation, approximate ESS, naive IID SE, batch-means SE, drift/trend, skewness and excess kurtosis.
- Audited tree depths 3/4/5 under correlated Gaussian and uncorrelated Uniform reward models; fixed latent environment per condition; eight independent UCT seeds x 2,048 samples per seed; PST height 1; exact finite-tree Q* reference.
- Mean absolute bias at depths 4/5: correlated Gaussian 0.06018 / 0.04569; uncorrelated Uniform 0.00843 / 0.00878. Batch-means SE exceeded naive IID SE in all six conditions. Descriptive interval hit rates were poor in several conditions; eight sequences do not establish formal coverage.
- Key interpretation: finite-budget UCT returns may be biased relative to optimal continuation Q*. Variance inflation cannot fix mean bias. Do not interpret Gaussian posterior covariance as calibrated after these observations.
- Targeted UCT/PST/Gaussian/bandit-tree/diagnostic suite: 51 passed in 12.70s; compileall passed. Full suite NOT VERIFIED. No confirmatory seeds or gate promotion. G4 remains OPEN / NOT PASSED.
- Next: variance/bias decomposition; persistent-vs-frozen-policy-vs-oracle controls; independent environment seeds, all frontier leaves and exploration-parameter grid; predefine calibration acceptance criteria.
- See `docs/UCT_Rollout_Dependence_Audit_v6_27.md`, `results/dev/uct_rollout_dependence_audit_v6_27.json`, `CURRENT_STATUS_v6_27.md`.


## v6.28 execution — controlled rollout-error decomposition (2026-12-02)

- Added `rollout_decomposition.py` and the v6.28 all-frontier-leaf experiment; four independent latent environments per depth/model condition, 4,096 samples/control.
- Results: depth-4 mean absolute adaptive-UCT bias 0.04731 (correlated Gaussian) and 0.00850 (uncorrelated Uniform); oracle Monte Carlo gaps 0.01112 and 0.00029. Depth-3 biases 0.00649 and 0.00315.
- Oracle uses evaluation-world latent means; it is a privileged diagnostic, not a fair learned-policy comparator. The decomposition still does not isolate adaptive-tree effects from rollout-policy randomness.
- Targeted tests 13 passed. Compileall run before packaging. Full integrated suite NOT VERIFIED. G4 remains OPEN / NOT PASSED; no confirmatory seeds or gate promotion.
- Next: disjoint-world frozen-policy training/evaluation against adaptive UCT and privileged oracle, matched transition/reward sampling budgets, then exploration/budget sensitivity.

## v6.29 — disjoint-world frozen-policy transfer (2026-12-02)

- Implemented a state-wise majority continuation policy trained from 64 separate latent training worlds using exact training-world optimal-action labels; evaluated on 16 disjoint held-out worlds per condition.
- Compared frozen policy, persistent adaptive UCT, and privileged evaluation-world oracle over all four height-1 PST state-actions, 2,048 samples per method/candidate. Frozen noisy and noise-free results retained; primary policy bias uses noise-free returns.
- Mean absolute bias (frozen / adaptive UCT / privileged oracle): depth-3 correlated Gaussian 0.15904 / 0.02199 / 0.00905; depth-3 uncorrelated Uniform 0.00968 / 0.00413 / 0.00044; depth-4 correlated Gaussian 0.44103 / 0.04980 / 0.00873; depth-4 uncorrelated Uniform 0.01293 / 0.00671 / 0.00036.
- Interpretation: cross-world fixed policy transfer fails on this pilot; likely instance dependence. Training labels use latent training-world values (privileged supervised diagnostic), and only one policy-training replicate was run. This does not isolate UCT adaptation, prove UCT superiority, or calibrate Gaussian likelihoods.
- Targeted tests: 19 passed. Compileall passed. Full integrated suite NOT VERIFIED. G4 OPEN / NOT PASSED; no confirmatory seeds.
- Next: same-latent-world split with training observations and disjoint held-out transition/reward RNG streams; freeze learned policy before evaluation.
- Artifacts: `current/v6.2/docs/Frozen_Policy_Transfer_Audit_v6_29.md`, `current/v6.2/results/dev/frozen_policy_transfer_v6_29.json`, `CURRENT_STATUS_v6_29.md`.

## v6.30 — same-world frozen-policy diagnostic (2026-12-02)

- Added same-latent-world frozen-policy training from 64 independent noisy observations per arm, then evaluated on disjoint RNG streams. 12 latent worlds/condition × 4 training replicates/world; all height-1 frontier state-actions; 1,024 evaluation samples/method/candidate.
- Mean absolute noise-free bias vs exact Q*: depth 3/4 correlated Gaussian same-world frozen 0.01246/0.01704 vs adaptive UCT 0.03008/0.06197; uncorrelated Uniform 0.00115/0.00127 vs 0.00454/0.00673. Privileged oracle 0.01217/0.01484 and 0.00056/0.00054.
- This supports the interpretation that v6.29's cross-world transfer failure mattered, but the v6.30 frozen policy receives 64 direct observations from every arm. It is not a matched-information/computation comparison and is not a deployable active-learning baseline.
- Targeted suite: 21 passed. Full integrated suite NOT VERIFIED. G4 OPEN / NOT PASSED; no confirmatory seeds or gate promotion.
- Next: budget-matched active-learning/frozen-policy controls; separate policy regret from rollout-mean bias.
- See `current/v6.2/docs/Same_World_Frozen_Policy_Audit_v6_30.md` and `current/v6.2/results/dev/same_world_frozen_policy_v6_30.json`.

## v6.32 — UCT policy extraction and exploration audit (2026-12-02)

- Added explicit UCT policy extraction with LEFT/RIGHT/seeded-random fallback and visited/fallback coverage diagnostics.
- Audited depth 3/4, two reward models, six independent worlds per condition, all height-1 frontier state-actions, 3 exploration coefficients, and 3 fallbacks. Exact DP policy value is used for scoring.
- At depth-4 correlated Gaussian, mean policy regret was 0.13909 (c=0.5), 0.08515 (c=sqrt(2)), 0.07237 (c=2). Fallback variants were effectively indistinguishable because almost all states were visited. This is not a globally tuned coefficient result; no held-out tuning split.
- Search wall times recorded descriptively only; no matched end-to-end runtime claim.
- New tests: 3 passed; compile check passed. Full integrated suite NOT VERIFIED. G4 OPEN / NOT PASSED; no confirmatory seeds.
- Next: disjoint tuning/held-out worlds, larger environment sample, matched primitive-operation and wall-clock comparisons.
- See `current/v6.2/docs/UCT_Policy_Extraction_Audit_v6_32.md` and `current/v6.2/results/dev/uct_policy_extraction_audit_v6_32.json`.

## v6.33 — held-out exploration tuning audit (2026-12-02)

- Implemented a strict tuning/held-out split for persistent UCT exploration coefficients {0.5, sqrt(2), 2.0}; 8 tuning and 16 held-out latent environments per depth/reward-model condition; all four height-1 PST state-actions; fixed budget of 4 rollout samples per terminal arm; LEFT fallback fixed before tuning.
- Hyperparameter selection used only tuning-world mean exact policy regret. Held-out environments had disjoint seed ranges and were evaluated without changing the selected coefficient. Added 1,152 candidate-level records, per-world aggregate uncertainty summaries, node counts and wall-clock diagnostics.
- Tuning-selected coefficient matched the lowest held-out grid mean in only 1/4 conditions. Selected-vs-best-heldout grid means: depth-3 correlated Gaussian sqrt(2): 0.05065 vs 2.0: 0.04378; depth-3 uncorrelated Uniform 0.5: 0.00482 (also held-out best); depth-4 correlated Gaussian 2.0: 0.06637 vs sqrt(2): 0.06045; depth-4 uncorrelated Uniform 0.5: 0.01094 vs sqrt(2): 0.01006. Do not use post-hoc held-out winners as selected settings.
- Interpretation: exploration ranking is unstable under this small tuning/held-out design; no global coefficient or generalization claim. Descriptive intervals and 16 held-out worlds are not confirmatory. Runtime is machine-dependent; no matched primitive-cost claim.
- Targeted regression group: 33 passed in 1.05s; compileall passed. Full integrated suite NOT VERIFIED. G4 OPEN / NOT PASSED; no posterior likelihood calibration, gate promotion, or confirmatory seeds.
- Next: freeze tuning-only selections and evaluate on a genuinely new environment/seed split; add primitive operation, memory and end-to-end cost ledger; preregister acceptance criteria and sample-size rationale before confirmatory work.
- Artifacts: `current/v6.2/experiments/uct_heldout_hyperparameter_audit_v633.py`, `current/v6.2/results/dev/uct_heldout_hyperparameter_audit_v6_33.json`, `current/v6.2/tests/test_uct_heldout_tuning_v633.py`, `CURRENT_STATUS_v6_33.md`.

## v6.37 — 2026-12-02 — Larger nested UCT precision audit

- Ran 48 latent worlds × 8 independent search streams across depth 3/4, two reward models, three frozen exploration coefficients, and four candidate state-actions.
- Produced 18,432 candidate records and 4,608 world/replicate aggregates.
- Added 5,000-draw world-cluster bootstrap mean intervals and paired-world contrasts.
- Correlated-Gaussian results descriptively favor c=2.0 over c=0.5; Uniform results do not identify a stable winner. No tuning or selection performed.
- Policy disagreement remains substantial; no causal claim.
- Limitation explicitly recorded: policy maps not serialized, so world-level regret/disagreement correlation unavailable.
- Targeted tests and compilation passed; full integrated suite NOT VERIFIED.
- G4 remains OPEN / NOT PASSED; no confirmatory seeds generated.

## v6.43 — release continuity reconciliation and precision plan

The supplied v6.42 full-workspace ZIP was audited and found stale: its internal workspace stops at v6.38 and omits the v6.39–v6.42 artifacts. The v6.41 archive is the last verified complete checkpoint and contains v6.39–v6.41 source, docs and raw results. The prior conversational v6.42 results have no matching source/raw artifact and are marked UNVERIFIED; they are excluded from evidence.

Using actual v6.41 run-level raw JSON (48 worlds × 8 runs/cell), added deterministic world-cluster bootstrap precision projections at target n=48,64,80,96,120,160; 3,000 draws per cell/target. Under the planning criterion max 95% correlation-interval half-width ≤0.07 across all 12 cells, n=96 worlds per depth×reward stratum is the smallest tested target. Proposed development replication: 384 unique worlds, 8 runs/world/coefficient, 3 frozen coefficients, 9,216 runs, 36,864 candidate records. This is not formal power or confirmatory evidence.

Targeted tests: 11 passed; compileall passed. Full integrated suite NOT VERIFIED. No parameter retuning, no gate promotion, no confirmatory seed generation.

## v6.44 update

See package `CURRENT_STATUS_v6_44.md`. Fresh seed replication executed at 96 worlds per depth×reward stratum with atomic checkpoints and full seed ledger. All 1,152 units verified. Effort-adjusted within-world disagreement coefficients are positive in all 12 exploratory cells with 2,000-draw world-cluster intervals excluding zero. Observational only; no tuning or gate promotion. Full suite NOT VERIFIED.


## v6.45 — coverage sensitivity and multiplicity-aware inference (2026-12-02)

- Reopened verified v6.44 aggregate JSON; validated all 9,216 run records across 12 cells (96 worlds × 8 replicates). No new search runs or seeds.
- Added within-world coverage-adjusted sensitivity; coverage was estimable in 7/12 cells and explicitly omitted where within-world variation was zero. Largest absolute coefficient shift ≈0.000271.
- Compared primary model with wall-time omitted and coverage-only adjustment; coefficients remained close.
- Added paired-world cluster bootstrap max-|t| across the 12 primary coefficients (2,000 draws; shared world resamples across the three exploration values within each depth × reward stratum). Critical value 2.8746; all 12 simultaneous intervals exclude zero. Adjusted p-values at Monte Carlo floor ≤1/2001; not exact zero.
- Results are secondary reanalysis of v6.44, observational, non-causal, and not independent replication. No parameter tuning, no gate promotion, no confirmatory seeds.
- New tests: 3 passed; compileall passed. Full integrated suite NOT VERIFIED.
- Next: external mathematical/statistical review, then preregister a new confirmatory seed family and multiplicity plan.


## v6.49 — non-oracle realized-return external-outcome diagnostic (2026-12-03)

- Reopened the v6.48 full integrated workspace and verified the v6.48 package manifest (1,467/1,467) and workspace manifest (3,369/3,369) before changes; ZIP integrity passed (3,509 entries).
- Read the supplied `Continue Audit Review` export. The export contains the substantive v6.46–v6.48 continuation but includes a `Loading older messages…` placeholder; earlier project constraints were cross-checked against the current master plan, state and governance files.
- Audited v6.48: grouped-by-world fold isolation is implemented correctly; the outcome is oracle-dependent; peer disagreement requires eight same-world UCT runs; and its bootstrap intervals condition on the fitted fold models rather than refitting them.
- Added `src/aether_v6/uct_policy_evaluation.py` for independent-stream realized terminal-reward evaluation of a frozen candidate action plus continuation policy.
- Added `experiments/uct_realized_return_external_outcome_v649.py`. It reuses v6.44 policies/worlds, uses 512 fresh evaluation episodes per candidate policy, shares common random numbers across policies for each world/candidate leaf, and verifies zero overlap with the v6.44 search-seed ledger.
- v6.49 evaluation: 36,864 candidate policy maps, 9,216 run records, 18,874,368 policy-evaluation episodes, 1,536 evaluation RNG streams, zero search/evaluation seed overlap. The equal-weighted macro-average relative RMSE reduction was 1.12% (exploratory paired stratified world-cluster interval 0.32%–1.95%, conditional on fitted CV models). The cell pattern was heterogeneous; 9/12 point estimates improved and 3/12 worsened.
- Uniform-condition evaluation Monte Carlo SE remained 19.5%–27.6% of run-outcome SD at 512 episodes. The peer-run cost, four-leaf equal-weighting, training-model uncertainty and multiplicity remain limitations.
- Added full report, status files, targeted tests, and synchronized `STATE.md`, `Master_Plan_v6.md`, README, source-of-truth map and gate ledger. Historical P0–P11 / Track A / Track B and prior v6.44 source/checkpoints were not modified.
- New v6.49 + v6.48 targeted tests: 11 passed. Relevant UCT regression group: 38 passed. `compileall src tests experiments`: passed. Full integrated suite: NOT VERIFIED; execution was interrupted by the tool's 60-second execution limit.
- No new UCT searches, confirmatory roots, confirmatory seed manifest, coefficient selection, or gate promotion. G0 external review outstanding; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 not frozen.

### Next action

Independent statistical review and resolution of the outcome estimand, peer-run cost, evaluation precision, and bootstrap/model-training uncertainty. Only then draft/freeze a fresh-world protocol; do not generate confirmatory seeds before the applicable master-plan gates pass.

- Final v6.49 integrity manifests regenerated and independently verified: package 1,475/1,475 and workspace 3,379/3,379; zero mismatches.


## v6.77 — comparator pipeline coverage audit (2026-12-03)

Audited all 33 active experiment scripts and the method-level instrumentation. None directly imports the resource instrumentation modules. Identified incomplete pipeline coverage, absent phase chronology/overlap checks, DQN training time mislabeling, BMPS wrapper serial-use assumptions, and CPU-scope distinctions. Audit only; no experiments or gate promotions.

## v6.78 — fail-closed pipeline assembly (2026-12-03)

Added sequential `PipelineRecorder`/pipeline assembly, required phase coverage, interval-duration checks, overlap rejection, provenance/resource requirements, and unallocated wall residual reporting. Corrected DQN training phase labeling and native-work aggregation. Focused suite: 62 passed; compileall passed; AST 163 files and JSON 1,258 files parsed. Full suite timed out after approximately 64% at 300 seconds; NOT VERIFIED. Existing 33 experiment scripts remain unwired to the new recorder. No benchmark/confirmatory runs or gate promotions.


## 2026-12-04 — v6.94–v6.96 Exact-DP and DQN continuation batch

Exact DP: repaired the recursive state cap so active recursion frames reserve capacity before expansion; added independent brute-force oracle tests; exposed the root optimal action (arm index or STOP); rejected boolean state/cost inputs. DQN: replaced weights-only checkpoints with schema-v2 resumable state (optimizer, replay, RNG, counters, loss history and in-flight episode); added strict compatibility/content validation and per-call training-step accounting. A split CPU training run (13 + checkpoint/restore + 24 steps) matched the uninterrupted 37-step run at model/replay/counter level. Selected regression suite: 164 passed, one existing sklearn GP convergence warning; compileall passed; AST 176 files and JSON 1,266 files parsed. Full integrated suite NOT RUN / NOT VERIFIED; prior isolated resource-harness timeout remains NOT VERIFIED. Exact-DP horizon-25 feasibility, atomic disk checkpointing, CUDA/GPU bitwise continuation and process-tree resource parity remain unestablished. No benchmark-scale/confirmatory runs, no tuning campaign and no gate promotion. G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN. See `current/v6.2/docs/review/AETHER_v6_94_v6_96_ExactDP_DQN_Continuation_Audit.md`.

## 2026-12-04 — v7.03–v7.05 isolated comparator wrapper and DQN lifecycle

Added POSIX-fork whole-adapter wrapper preserving adapter output/native units/phase fields and attaching outer wall plus sampled process-tree CPU/RSS/GPU provenance. DQN checkpoint load/save can be accounted under setup/logging. Targeted suites: 113 passed; one disjoint partition: 133 passed. Full collection: 533 tests; three of four interleaved partitions timed out at 180 seconds, one passed 133; full suite NOT VERIFIED. Fork multithreaded-process warning remains. Family-specific wrapper migration/parity is not yet complete. No confirmatory runs or gate promotions.


## v7.06–v7.08 — Spawn-safe family isolation (2026-12-04)

Added an import-path worker using multiprocessing `spawn`, avoiding inherited parent thread pools/CUDA contexts through `fork`. Registered seven adapter families: bandit, VOC, BMPS, BAMCP, UCT, Exact DP and DQN. Direct-vs-spawn output/native-counter parity is verified for bandit and Exact DP only; the other registered families remain pending individual parity fixtures. Combined selected suites: 87 passed; Python compileall passed; AST 181 files and JSON 1,268 files parsed. Full suite remains NOT VERIFIED and the earlier timeout remains unresolved. Legacy fork wrapper still emits Python 3.13 multithreaded-process warnings. No confirmatory runs, benchmark-scale runs, tuning campaign or gate promotion. See `current/v6.2/docs/review/AETHER_v7_06_v7_08_Spawn_Safe_Family_Isolation_Audit.md`.

## v7.09–v7.11 — full comparator spawn parity and eligibility audit (2026-12-04)

Added direct-versus-spawn parity tests for VOC, BMPS, BAMCP Arena, BAMCP Chain, and generic finite-horizon UCT; retained existing bandit and Exact-DP parity. Added a serializable `DQNWorkerSpec` CPU worker that constructs the agent inside the spawned child and accounts for checkpoint load/setup and save/logging phases. DQN CPU lifecycle output/native-counter parity and checkpoint-I/O phase tests pass. Full test suite at main batch revision: 545 passed, 4 warnings, 123.42 seconds using `PYTHONPATH=src:.`; final validation-only DQN worker-spec hardening added one test and passed the focused 13-test spawn/isolation suite, but the final full rerun hit the execution limit. Prior collection failure was due to omitting the project root from PYTHONPATH. Comparator eligibility matrix documents heterogeneous native units and objective limitations. Historical Track A Git metadata and unreachable objects preserved from corrected v7.08.1; no prior non-cache path may be removed. No benchmark-scale/confirmatory runs, new confirmatory seeds, tuning, independent review, or gate promotion. G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

## v7.12–v7.14 — repeatability, lifecycle coverage and eligibility (2026-12-04)

Added a versioned spawn-worker result envelope with SHA-256 checks for serialized output and canonical resource-record payload. Added repeated spawn-run determinism fixtures for Bayesian greedy bandit and Exact DP. Added explicit required/optional phase coverage for all seven comparator families, distinguishing decision episodes, planner episodes, multi-stage BMPS protocol, search calls, solver calls and DQN train/held-out evaluation. Added fail-closed pairwise eligibility checks for objective, evaluation unit, held-out world manifest, budget mode, native-work unit/cost model, and equal-wallclock hardware/measurement provenance. New tests 10 passed; existing spawn/isolation suite 13 passed; combined targeted run 23 passed in 29.64s. Compileall passed; AST 185 files and JSON 1,269 files parsed. Full v7.14 suite not rerun / NOT VERIFIED. No benchmark-scale/confirmatory runs, new confirmatory seeds, tuning, independent review or gate promotion. G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN. See `current/v6.2/docs/review/AETHER_v7_12_v7_14_Determinism_Lifecycle_Eligibility_Audit.md`.
