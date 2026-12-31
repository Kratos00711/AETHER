# Unified AETHER gate ledger

This ledger keeps workstreams separate. A status applies only to the named version and benchmark.

| Workstream | Gate/result | Status | Scope |
|---|---|---|---|
| P0–P11 / Track A | E1/H1 estimator validity | Failed | Registered tolerance missed |
| P0–P11 / Track A | E2/H2 THINK non-inferiority | Failed | Registered comparison failed |
| P0–P11 / Track A | E3/H3 global allocator | Failed | Equal split outperformed at N=16,64,256; N=4 inconclusive |
| P0–P11 / Track A | E4/H4 PROBE | Failed | Did not beat registered alternatives/exact-DP criterion |
| P0–P11 / Track A | E5/H5 CRR index | Failed | Registered rank-correlation criterion failed |
| P0–P11 / Track A | E6 forgetting | Bounded positive | λ=0.90 improved regret in four synthetic shift regimes; alarm limitations remain |
| Track B v1–v3 | G1 | Failed/no-go | Historical testbeds did not establish required planning advantage |
| Track B G1–G4 repo | G1 | Not passed | Development no-go for that version/testbed |
| Track B G1–G4 repo | G2 | Passed, narrow | Exact small-instance estimator calibration only |
| Track B G1–G4 repo | G3 | Passed, diagnostic | Privileged oracle headroom; not learned allocator efficacy |
| Track B G1–G4 repo | G4 | Not passed overall | Canonical BMPS/Dynamic VOC/IDS/BAMCP absent from full suite |
| Track B v4 frozen study | G1 | Passed, bounded | Designed complementary-parity synthetic task; not general external validity |
| Track B v4 frozen study | G2 | Passed, scoped | Exact small-instance estimator calibration as registered |
| Track B v4 frozen study | G3 | Passed, diagnostic | Latent-world oracle vs equal split |
| Track B v4 frozen study | G4 | Passed, restricted | Comparator set explicitly limited; major literature baselines excluded |
| Track B v4 frozen study | H2/H3/H4 | Passed, qualified | Synthetic task; H4 shares H3 reward estimand and adds p95 timing cap |
| Track B v4 frozen study | G6 | Passed technical freeze | Hash/seed integrity; not external replication or publication approval |
| Current v6.2 | G0 | Awaiting expert review | Independent human review required |
| Current v6.2 | G1 | Not passed | BAMCP not yet shown to beat strongest matched shallow planner by registered margin |
| Current v6.2 | G2 | Incomplete | Independent-world estimator calibration/uncertainty missing |
| Current v6.2 | G3 | Not demonstrated | Learned allocator headroom/fairness comparison missing |
| Current v6.2 | G4 | Incomplete | Canonical fidelity and equal tuning parity missing |
| Current v6.2 | G5 | Incomplete | End-to-end runtime/power gate missing |
| Current v6.2 | G6 | Not frozen | No confirmatory protocol/seed freeze |

**Never combine these rows into a single pass rate.** They refer to different experiments, versions, estimands and evidence classes.


## v6.6 update

| Workstream | Gate/result | Status | Scope |
|---|---|---|---|
| Current v6.6 | G0 | Awaiting expert review | Independent human mathematical review required |
| Current v6.6 | G1 | Not passed | Corrected BAMCP pilot has not shown reliable superiority to depth-2 expectimax |
| Current v6.6 | G2 | Open | Finite-world interval work exists; sequential posterior-state calibration remains incomplete |
| Current v6.6 | G3 | Not demonstrated | Allocator headroom/fairness stress tests remain |
| Current v6.6 | G4 | Open | V-IDS formula repaired; selected IDS/V-IDS convergence and KG one-step checks pass; full canonical fidelity and tuning parity remain |
| Current v6.6 | G5 | Incomplete | Integrated matched-budget/runtime/power comparison remains |
| Current v6.6 | G6 | Not frozen | No confirmatory seed manifest generated |

The v6.6 changes do not upgrade any gate to passed.


## v6.7 update

The IDS/V-IDS pair-mixture optimizer has passed a 2,500-case randomized numerical stress check against independent pairwise analytic enumeration. This is component-level evidence only. G4 remains open; no other gate changes.

## v6.8 update — 2026-12-01

G4 supporting evidence: IDS/V-IDS posterior statistics independently compared against adaptive Beta-integral quadrature across eight development states. This does **not** close G4. Full canonical policy fidelity, tuning parity, matched-budget and runtime comparisons remain open. No confirmatory seeds generated.

## v6.9 update — 2026-12-01

- G4 remains OPEN. IDS/V-IDS MC statistics were compared with independent quadrature across 2–8 arms and 20k–200k draws.
- Quadrature now fails closed on QUADPACK IntegrationWarning/non-finite estimates. Two highly singular small-Beta-shape cases are explicitly rejected pending endpoint-robust integration.
- No confirmatory seeds generated; no gate promotion.


## v6.12 update — numerical reference only

The high-precision IDS/V-IDS reference accepts finite positive Beta shapes as candidates, but retains normalization rejection. One sub-0.5 two-arm case passed precision doubling; more singular cases were rejected. This does not close G4. Full v6.12 suite status is NOT VERIFIED because the run exceeded the available execution time during existing slow IDS quadrature/optimizer tests. No confirmatory seeds generated.


## v6.13 update — no scientific gate promotion

The v6.13 changes are test-runtime-only. IDS optimizer and VOC targeted test files pass independently; the aggregate package suite remains NOT VERIFIED after 300-second timeouts. G0 awaiting review; G1 not passed; G2–G5 open/incomplete; G6 not frozen. No confirmatory seeds generated.


### v6.14 update
KG's one-step Beta-Bernoulli specialization and horizon scope are now explicitly tested. This is a narrow baseline-fidelity improvement only; G4 remains OPEN pending canonical benchmark replication and matched tuning/runtime parity.


## v6.15 — BMPS horizon-fidelity repair

- Finding: evaluators and exact DP previously permitted h computations plus implicit STOP; canonical paper specifies h total actions with final STOP, hence h-1 computations.
- Repair: all BMPS episode paths and exact DP now enforce h-1. Targeted BMPS suite 16 passed; compileall passed; aggregate suite timed out at 300s (~52%) and is NOT VERIFIED.
- G4 remains OPEN; no confirmatory seeds. Remaining: paper BO protocol, 5-best-vector selection on 5,000 episodes, 2,000 independent test episodes per condition, k=2..5, h=25, cost grid 1e-4..1e-1, and compute-overhead accounting.

## v6.16 update — BMPS protocol infrastructure

BMPS now has an explicit train/selection/test orchestration harness using the paper-reported episode budgets and pairwise-disjoint seed partitions. This is implementation infrastructure only; it is not a paper-scale replication or confirmatory experiment. The full suite remains NOT VERIFIED after a 300-second timeout. G4 remains OPEN / NOT PASSED; G0–G6 status otherwise unchanged. No confirmatory seeds generated.


## v6.17 update — Static/Dynamic VOC restricted reference

A deterministic adaptive-quadrature reference now cross-checks Static/Dynamic VOC in the restricted independent-Gaussian deterministic root-group tree. Targeted VOC tests: 15 passed. One near-zero nested-MC comparison retained a negative MC mean with a discrepancy of 1.29 replicate standard errors; it was not clipped. This is component-level evidence only. Full MCTS/search-graph fidelity, canonical examples, stopping-policy parity and wall-clock/tuning parity remain open. G4 remains OPEN / NOT PASSED. Full integrated suite not verified; no confirmatory seeds generated.


## v6.18 update — VOC policy semantics

Static/Dynamic VOC pilot terminal choices now follow the corresponding static phi and dynamic psi values; a common posterior expected-max decision is retained as a sensitivity diagnostic. Stopping now distinguishes the paper's all-candidate-VOC-zero condition (deterministic quadrature only in the restricted Gaussian model) from a nonpositive finite-MC heuristic. Actual computation counts are recorded. Targeted VOC suite: 21 passed; compileall passed; full suite NOT VERIFIED (150 collected, 300s timeout after 86 tests reported progress). G4 remains OPEN / NOT PASSED. No confirmatory seeds generated.


## v6.19 update — VOC comparator identity

The former VOC pilot `uct` comparator was found to be a custom hierarchical UCB heuristic rather than canonical UCT/MCTS. New runs use the label `hierarchical_ucb`; the legacy function name warns and remains for compatibility. The heuristic is excluded from canonical baseline claims. G4 remains OPEN / NOT PASSED; no gate promotion or confirmatory seeds.

## v6.20 update — UCT reference scope

- Generic finite-MDP UCT reference and exact Bellman toy oracle added.
- Targeted combined tests pass; full integrated suite not verified.
- This does not close G4: continuous-observation Gaussian metareasoning state/transition/rollout fidelity and matched compute/time budgets remain outstanding.
- G0 open; G1 not passed; G2/G3/G4/G5 open; G6 not frozen. No confirmatory seed manifest.


## v6.21 update — Gaussian posterior groundwork

- Added exact correlated multivariate Normal posterior updates and continuous transition-sampler support in generic UCT.
- Targeted tests: 14 passed; compileall passed. Full integrated suite not verified in this increment.
- G4 remains open: no canonical Gaussian VOC MCTS reproduction yet. No confirmatory seeds.

## v6.22 update — Gaussian metareasoning MDP integration

- Added a restricted finite-horizon Gaussian metareasoning MDP with fixed linear-Gaussian computation actions, correlated posterior updates, continuous observation sampling and terminal posterior-mean recommendation.
- Connected it to generic UCT without discretizing observations or quantizing posterior states.
- Targeted Gaussian MDP + posterior + UCT tests: 19 passed in 4.58s; compileall passed.
- This is development infrastructure only, not canonical Sezener–Dayan partial-search-graph MCTS. G4 remains OPEN / NOT PASSED; G0 open, G1 not passed, G2/G3/G5 open, G6 not frozen. Full integrated suite NOT VERIFIED. No confirmatory seeds generated.

## v6.23 update — PST value-semantics reference

A restricted deterministic PST now implements posterior-mean static `phi_n` and joint-posterior dynamic `psi_n` values, plus noisy leaf-computation posterior updates. The Jensen/boxes example and one-computation Proposition 1 bound check pass (4 targeted tests). This is component-level source alignment only; stochastic bandit-tree transitions, VOC-greedy candidate selection, UCT leaf sampler, paper hyperparameter grid and matched benchmark remain absent. G4 stays OPEN / NOT PASSED. G0 OPEN; G1 NOT PASSED; G2/G3/G5 OPEN; G6 NOT FROZEN. Full integrated suite NOT VERIFIED. No confirmatory seeds.

## v6.24 gate update

No gate status changes. The Sezener–Dayan stochastic bandit-tree environment and exact ground-truth root evaluator are now implemented and targeted-tested. This is benchmark infrastructure, not baseline fidelity acceptance. G4 remains OPEN / NOT PASSED until VOC(phi_n), rollout sampler, tuning parity and paper benchmark comparisons pass. Full suite NOT VERIFIED; no confirmatory seeds generated.


## v6.25 gate update — 2 December 2026

No gate status changes. Static stochastic PST recursion and one-step VOC(phi) reference added; exact height-4 PST/environment root-value cross-check passes. Appendix D observation-noise values are interpreted as variances under the paper's Normal covariance notation; v6.24 SD-based historical outputs are preserved but invalid for corrected benchmark use. Targeted combined tests 41 passed; compileall passed; complete suite timed out at about 57% / NOT VERIFIED. G4 remains OPEN / NOT PASSED; no confirmatory seeds.


## v6.26 update

- G4: partial Sezener–Dayan UCT rollout integration evidence added. Persistent UCT trees now generate cumulative rollout returns for stochastic PST leaf state-actions and can update the Gaussian posterior. The rollout process is adaptive/non-stationary; likelihood variance calibration, broader depth/reward-model validation, paper tuning parity and full budget replication remain outstanding. G4 stays OPEN / NOT PASSED.
- G0 open; G1 not passed; G2/G3/G5 open; G6 not frozen. No confirmatory seeds generated.

## v6.27 update — UCT rollout likelihood calibration blocker

The persistent UCT rollout sampler was audited on depths 3–5 under correlated-Gaussian and uncorrelated-Uniform rewards. Material finite-budget mean bias occurred at depths 4/5; batch-means SE exceeded naive IID SE in all six conditions; descriptive interval hit rates were poor in several conditions (only eight replicate sequences, so not formal coverage estimates). Small lag-1 autocorrelation/estimated ESS does not establish IID validity. The Gaussian likelihood/posterior uncertainty for these adaptive rollout observations is NOT CALIBRATED. G4 remains OPEN / NOT PASSED; no gate promotion and no confirmatory seeds.


## v6.28 gate update — rollout error components

Exact first-edge transition-value variance and privileged oracle-policy noisy/noiseless controls are now available across depth 3/4, both reward models, four independent environments, and all height-1 PST frontier leaves. Persistent UCT retains material depth-4 bias (mean absolute 0.04731 correlated Gaussian; 0.00850 uncorrelated Uniform). The oracle control uses evaluation latent means and is diagnostic only. Frozen-policy disjoint-world control remains outstanding; therefore UCT adaptation and rollout-policy randomness are not yet separately identified. G4 remains OPEN / NOT PASSED; no likelihood calibration claim, no gate promotion, no confirmatory seeds.

## v6.29 update (2026-12-02)

No gate changes. G4 remains OPEN / NOT PASSED. Cross-world frozen-policy transfer pilot is a negative diagnostic, not a canonical baseline acceptance result. One training-policy replicate and 16 evaluation worlds per condition are insufficient for confirmatory inference; UCT rollout likelihood/posterior calibration remains unresolved.

## v6.32 update

No gate changes. UCT extraction fallback variants and exploration coefficients were audited on six worlds per condition. Fallback effects were negligible; exploration sensitivity was material in depth-4 correlated Gaussian. The grid is diagnostic, not held-out tuning/confirmation. G4 remains OPEN / NOT PASSED; rollout likelihood calibration and canonical baseline fidelity remain unresolved. Full integrated suite NOT VERIFIED; no confirmatory seeds generated.

## v6.33 held-out exploration tuning update

A tuning/held-out split now prevents direct reuse of held-out environments for selecting UCT exploration coefficients. The tuning-selected value achieved the lowest held-out grid mean in only one of four depth/reward-model conditions. This is a small-sample development signal of hyperparameter-ranking instability, not a confirmatory generalization result. No gate changes: G4 remains OPEN / NOT PASSED; adaptive rollout mean and Gaussian likelihood calibration remain unresolved; canonical baseline fidelity and matched computational-cost comparisons remain incomplete. Full integrated suite NOT VERIFIED; no confirmatory seeds generated.


## v6.34 fresh-seed parameter replication

The exploration coefficients selected only on v6.33 tuning worlds were frozen and evaluated on a new deterministic seed range (24 worlds/condition). The frozen value was not the lowest fresh-grid mean in any of four conditions. Treat as development evidence of tuning instability only; do not retune on this split. Cost ledger includes rollout count, UCT simulations, terminal bypasses, node count and wall time, but does not establish hardware-normalized primitive-cost parity or memory bytes. G4 remains OPEN / NOT PASSED; rollout likelihood calibration unresolved. Full suite NOT VERIFIED; no confirmatory seeds generated.


## v6.35 nested policy variance audit

No gate changes. The fixed-world/four-independent-search-stream design exposes material policy instability (pairwise state-action disagreement 0.255–0.495) in the current development benchmark. Nested variance components are imprecise at four replicates/world; clipped zero components do not prove absent world heterogeneity. No parameter retuning, no confirmatory seeds, and no posterior calibration claim. G4 remains OPEN / NOT PASSED; full integrated suite NOT VERIFIED.

## v6.37 update — larger nested UCT development replication

Expanded the nested design from 24×4 to 48 independent worlds × 8 search streams, retaining the frozen exploration grid and fallback. Added 5,000-draw world-cluster bootstrap intervals and paired-world contrasts. Correlated-Gaussian cells show lower descriptive regret at c=2.0 than c=0.5; Uniform contrasts remain uncertain. Policy disagreement remains 24–34% in correlated Gaussian and 47–48% in Uniform. This is development evidence only: no coefficient selected, no confirmatory seed manifest, no posterior calibration claim. Policy maps were not serialized, preventing world-level joint regret/disagreement analysis. G4 remains OPEN / NOT PASSED; full integrated suite NOT VERIFIED.

## v6.38 policy observability update

No gate changes. Full policy maps are now serialized and world-level regret/disagreement associations estimated with 5,000 world-cluster bootstrap draws. Results vary by depth, reward model and exploration coefficient; several cells are positive, several intervals include zero. This does not establish causality or a universal regret explanation; the v6.37 seeds were replayed, not independently replicated; intervals are unadjusted. No coefficient selected and no confirmatory seeds. G4 remains OPEN / NOT PASSED; full integrated suite NOT VERIFIED.


## v6.39 coverage/robust association update

No gate changes. Policy-map representation coverage is 100% because fallback actions are explicitly represented; actual visit coverage is slightly lower for some depth-4 candidates. Per-state visit masks were not retained in v6.38, so visited-only disagreement cannot be identified. Pearson/Spearman/Kendall results remain heterogeneous, exploratory, unadjusted and noncausal. No retuning or confirmatory seed generation. G4 remains OPEN / NOT PASSED; full integrated suite NOT VERIFIED.

## v6.41 note — 2026-12-02

No gate status changed. The v6.41 within-world run-level association is a deterministic reanalysis of v6.40 data, not independent or confirmatory evidence. It does not establish causality, Gaussian likelihood calibration, or canonical baseline fidelity. G0 review remains outstanding; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 not frozen.

## v6.43 release integrity and design status

No scientific gate changed. The v6.42 full-workspace ZIP supplied for continuation is stale (internal contents stop at v6.38); the reported v6.42 experiment is unverified without source/raw result artifacts. v6.41 is the last verified experiment checkpoint. v6.43 precision planning from v6.41 data is a development design analysis only. G0 review outstanding; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 not frozen. No confirmatory seeds generated.

## v6.44 — no gate promotion

The fresh-seed checkpointed UCT replication provides development evidence that run-level leave-one-out policy disagreement remains positively associated with exact policy regret after within-world demeaning and adjustment for measured tree-node count and sampling time. The result is observational, exploratory, and not multiplicity-adjusted. It does not establish causality or a method improvement. Tree simulations were constant within world/condition; visitation coverage was near-ceiling and not stably adjustable across all cells. G0 review remains outstanding; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 not frozen. Full integrated suite NOT VERIFIED; no confirmatory seeds generated.


### v6.45 update
Coverage sensitivity and maxT multiplicity analyses are development-only reanalyses of v6.44. They do not promote any gate. G0 review remains outstanding; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 not frozen.

### v6.46 review update
No gate promotion. Internal reproducibility audit exactly reconstructed v6.44 disagreement metrics and found strict common-support sensitivity results close to the original estimand. This does not constitute external independent mathematical review or causal identification. G0 remains outstanding; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 not frozen. No confirmatory seed manifest.


## v6.47 update — no gate promotion

The v6.47 oracle action-quality audit is a secondary reanalysis of v6.44. It validates the exact Bellman-gap decomposition and finds positive exploratory within-world associations between peer disagreement and oracle action mismatch. It does not establish causality, external validity, canonical baseline fidelity, or posterior calibration. G0 external review outstanding; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 not frozen. No confirmatory seed manifest generated. Full integrated suite NOT VERIFIED.


## v6.49 predictive diagnostic update — no gate promotion

The v6.49 realized-return audit reuses v6.44 latent worlds and frozen search policies, so it is a development-only construct-validity analysis, not an independent replication. Its small macro-average predictive lift is exploratory and conditional on fitted CV models; condition-level effects are heterogeneous. The audit does not close G0 or G4 and does not establish causality, deployment utility, or algorithmic superiority. G0 external review remains outstanding; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 not frozen. No confirmatory seeds or runs generated.

## v6.51 — independent review readiness (2026-12-03)

No gate promotion. v6.51 is an internal source/design red-team audit and review-package preparation only. G0 remains OPEN until a qualified independent human review is received and blocking comments are resolved. G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 NOT FROZEN. No new worlds, searches, evaluation episodes, confirmatory seeds or runs.


## v6.52 update — protocol engineering only (2026-12-03)

v6.52 implements and tests grouped source-world fold assignment, source-world cluster bootstrap sampling, paired episode resampling helpers, and compute-cost schema validation. Targeted tests: 24 passed. These are reusable primitives, not an integrated confirmatory pipeline. No new worlds/searches/evaluation episodes/seeds; no gate promotion. G0 remains OPEN pending qualified independent human review; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 NOT FROZEN.


## v6.53 update — internal adversarial protocol audit (2026-12-03)

- Re-audited RT-01–RT-08 against the exact v6.52 implementation. Fixed tuple-ID sampling/coercion, complete-table finite reward validation in paired bootstrap, integer-byte and deadline-consistency checks in cost records, and linear-time grouped-fold label validation.
- Combined targeted regression suite: 28 passed. Full integrated suite NOT RUN / NOT VERIFIED.
- RT-01/RT-07 remain partially mitigated pending end-to-end nested grouped-CV integration. RT-02 helper defect fixed but v6.49 raw episode outcomes unavailable. RT-03/RT-05/RT-06 open. RT-04 schema hardened but comparator undefined. RT-08 remains open for intervention claims.
- No new worlds, UCT searches, evaluation episodes, confirmatory seeds or runs. No gate promotion. G0 OPEN; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 NOT FROZEN.


## v6.54 update — nested grouped-CV pipeline utility (2026-12-03)

- Added a nested grouped-CV runner with source-world grouping in outer and inner folds, inner-only hyperparameter selection, outer refit/evaluation, out-of-fold predictions, provenance validation, fold audit, and deterministic row-level fold manifest.
- Learned preprocessing must be inside the supplied estimator/Pipeline; a recording transformer test verifies fitting occurs only on each training partition. Caller-side preprocessing remains an integration risk.
- Six new synthetic-fixture tests passed. Combined targeted suite: 34 passed. Python compilation passed; full integrated suite NOT RUN / NOT VERIFIED.
- No actual AETHER held-out/confirmatory data, new worlds, UCT searches, evaluation episodes, or confirmatory seeds/runs used. No gate promotion. G0 OPEN; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 NOT FROZEN.

## v6.55 update — v6.49 run-level schema audit and nested-CV adapter (2026-12-03)

- Audited the exact in-memory `result_rows` schema in the v6.49 experiment script. The checked-in v6.49 aggregate JSON does not persist its 9,216 run-level rows or row-level OOF predictions; no raw run-level table was found in the integrated workspace. Historical rows/predictions were not reconstructed from aggregates.
- Added an explicit adapter for the exact v6.49 row fields, strict row/provenance/value/balance validation, and a wrapper around v6.54 nested grouped-CV per fixed `(depth, reward_model, exploration)` cell. Source-world ID remains the only grouping key; replicate is repeated within-world data.
- Synthetic tests validate the adapter and nested-CV behavior. Combined targeted regression suite: 34 passed; Python compilation passed. Full integrated suite NOT RUN / NOT VERIFIED.
- RT-03 remains OPEN: cell-wise execution is a compatibility path, not a scientific choice between separate and pooled context models. RT-04 remains OPEN: predictive feature-set comparison is not equal-resource algorithm comparison. RT-05 remains OPEN: no persisted leaf-level episode outcomes for precision planning. RT-06 remains OPEN: equal-weighted 12-cell macro is descriptive, not a justified target-population estimand. RT-08 remains open for intervention claims.
- No new worlds, UCT searches, evaluation episodes, confirmatory seeds or runs. No exploration coefficient selection/change. No gate promotion. G0 OPEN; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 NOT FROZEN.

## v6.56 update — raw-data recovery audit and episode capture infrastructure (2026-12-03)

- Verified the v6.44 checkpoint archive without running experiments: 1,152 checkpoint units, 36,864 candidate records and 36,864 policy maps. The v6.49 full and 128-episode pilot result JSONs contain only condition summaries; the 9,216 run-level rows, OOF prediction rows and episode-level reward vectors are not persisted. The v6.49 evaluator discards per-episode rewards.
- The v6.48 reconstructed rows have a different outcome (oracle action mismatch) and cannot substitute for v6.49 realized terminal rewards. No 18,874,368-episode replay was performed.
- Added a versioned episode-level evaluator and streaming gzip JSONL writer with SHA-256 manifest, SQLite uniqueness checks, and common-random-number pairing provenance checks. Added an approval-ready collection proposal only; no collection was authorized or run.
- New tests: 10. Selected combined capture/schema/nested-CV regressions: 34 passed. Broader selected UCT/protocol regression group: 65 passed. Python compilation passed; full integrated suite NOT RUN / NOT VERIFIED.
- No gate changes. RT-03/RT-04/RT-05/RT-06/RT-08 remain OPEN; G0 OPEN; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 NOT FROZEN. No new worlds, UCT searches, evaluation episodes, confirmatory seeds or runs.


## v6.57 — statistical design decision memo and independent review pack (2026-12-03)

- Formalized review candidates for RT-03–RT-06: context-specific primary models with pooled interaction sensitivity; primary predictive scope limited to conditional diagnostic increment given an acquired eight-search peer bundle; pilot-based fixed-N precision rule with provisional 5% relative MCSE target; benchmark-standardized macro estimand with one primary inference and secondary multiplicity family candidate.
- Operational/equal-resource superiority and causal benefit are explicitly excluded from the predictive claim; any such claim requires a separate randomized matched-resource intervention.
- Added machine-readable reviewer decision register and reviewer-only decision form. No independent reviewer has returned a decision; all scientific choices remain OPEN.
- Documentation/JSON validation only. No new worlds, searches, evaluation episodes, seeds, or confirmatory runs; no exploration coefficient selected/changed; no gate promotion. G0 OPEN; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 NOT FROZEN.


## v6.58 — independent review evidence and reproducibility package (2026-12-03)

- Added a source-linked RT-01–RT-08 traceability matrix, G0–G6 closure requirements, 22-file SHA-256 reviewer evidence register, and independent-review reproducibility checklist.
- Clarified that the v6.50–v6.57 conditional predictive-value study is supporting evidence and does not replace the v6 master-plan integrated matched-resource meta-decision hypothesis. Predictive association does not establish operational or causal benefit.
- No independent review received; no gate promoted. G0 OPEN; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 NOT FROZEN.
- Documentation/JSON/hash consistency checks only. Full integrated test suite NOT RUN / NOT VERIFIED. No new worlds, UCT searches, evaluation episodes, seeds, confirmatory runs, or exploration-coefficient changes. No new data collection and no reconstruction of historical outcomes.


## v6.58 — independent review evidence and reproducibility package (2026-12-03)

- Added a source-linked RT-01–RT-08 traceability matrix, G0–G6 closure requirements, 23-file SHA-256 reviewer evidence register, and independent-review reproducibility checklist.
- Clarified that the v6.50–v6.57 conditional predictive-value study is supporting evidence and does not replace the v6 master-plan integrated matched-resource meta-decision hypothesis. Predictive association does not establish operational or causal benefit.
- No independent review received; no gate promoted. G0 OPEN; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 NOT FROZEN.
- Documentation/JSON/hash consistency checks only. Full integrated test suite NOT RUN / NOT VERIFIED. No new worlds, UCT searches, evaluation episodes, seeds, confirmatory runs, or exploration-coefficient changes. No new data collection and no reconstruction of historical outcomes.

## v6.59 — development pipeline integration and full-procedure uncertainty (2026-12-03)

- Added a paired source-world cluster bootstrap that reruns inner model selection, outer refitting and OOF evaluation for both estimators on identical resamples/fold seeds. Original source-world IDs remain the fold grouping key; bootstrap draw IDs only distinguish repeated row provenance.
- Added a development workflow joining v6.56 episode capture, v6.55 run-schema validation, v6.54 nested grouped-CV, uncertainty estimation and hashable no-overwrite development report output. The end-to-end integration is tested only on synthetic fixtures and one fixed condition cell per call.
- New v6.59 tests plus v6.52/v6.54/v6.55/v6.56/v6.51 targeted regressions: 42 passed. Python compilation passed. Full 329-test integrated suite attempted but timed out and remains NOT VERIFIED.
- The 20-bootstrap minimum is a software-test floor, not an inferential recommendation. Caller-side preprocessing leakage remains possible if learned transformations are performed outside the estimator/Pipeline. Canonical baseline coverage/fidelity audit remains outstanding.
- No historical v6.49 outcomes reconstructed, no new worlds, UCT searches, AETHER evaluation episodes, confirmatory seeds/runs or data collection. No exploration coefficient changed. No gate promotion. G0 OPEN; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 NOT FROZEN.

## v6.60 update — canonical baseline fidelity and coverage audit (2026-12-03)

- Audited BMPS, Static/Dynamic VOC, IDS/V-IDS, KG, BAMCP, generic UCT and hierarchical-UCB against the active master plan, implementation files and existing tests. Added role-specific machine-readable contracts and an explicit no-universal-leaderboard rule.
- Confirmed paper-scale BMPS replication remains unexecuted; Static/Dynamic VOC remains partial with rollout calibration/bias concerns; IDS/V-IDS are restricted independent Beta-Bernoulli specializations; KG is one-step; BAMCP source-level fidelity remains under review and G1 is NOT PASSED. Generic finite-MDP UCT and hierarchical-UCB are not canonical Gaussian VOC UCT.
- Fixed the high-precision IDS reference to enforce its documented 2–5 arm and Beta-shape >= 0.5 supported domain. Added boundary tests.
- Selected comparator regressions: 98 passed across four batches. Python compilation passed. Full integrated suite NOT RUN / NOT VERIFIED.
- No environments, worlds, UCT searches, evaluation episodes, policy tuning, seeds or confirmatory runs. No gate promotion. G0 OPEN; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 NOT FROZEN.

## v6.61 update — VOC rollout adaptive-sequence and likelihood audit (2026-12-03)

- Reanalysed only the retained v6.26 eight-seed summary: mean rollout return 0.4589702 versus exact Q* 0.4651710; mean deviation -0.0062008; between-seed SE of replicate means 0.0011453; 7/8 replicate means below Q*. These are descriptive summaries, not a universal bias estimate or confidence interval.
- Clarified that persistent-UCT rollout mean minus Q* conflates finite-search continuation-policy approximation and Monte Carlo error. It is not identified pure Monte Carlo bias. Rollout variance cannot be replaced by terminal observation-noise variance.
- Added ordered-sequence autocorrelation, Newey–West and batch-means sensitivity diagnostics. Historical per-sample sequences are not retained, so these diagnostics cannot be retrospectively calculated for v6.26.
- New synthetic diagnostic and VOC regression group: 35 passed. Full integrated suite NOT RUN / NOT VERIFIED. No new worlds, UCT searches, evaluation episodes, tuning, seeds, data collection or confirmatory runs. No exploration coefficient changed.
- G0 OPEN; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 NOT FROZEN. No gate promotion.

## v6.62 update — BMPS paper-grid, exact-reference and protocol audit (2026-12-03)

- Source-checked Callaway et al. Section 4.2: k=2..5, h=25 total actions (24 computations), cost range 1e-4..1e-1, 10×1,000 training episodes, five shortlisted candidates × 5,000 selection episodes, and 2,000 test episodes per condition. The paper prose does not enumerate an exact discrete cost vector; a seven-point log grid is explicitly a proposal only.
- Identified that DQN is a published comparator but absent from the active package. Current GP/EI optimizer settings and 3,000 feature-MC draws/call are not source-verified author settings. Exact-DP state-vector upper bound reaches 131,128,140 for k=5/h=25; full-grid DP feasibility is unproven.
- Hardened BMPS feature/policy and exact-DP/blinkered input validation; protocol now rejects duplicate seeds within each train/selection/test partition. Added non-executing workload preflight: proposed 28 conditions, 37,000 nominal episodes/condition, 1,036,000 nominal episodes overall; no runs launched.
- Focused BMPS regression batch: 34 passed; one sklearn GP convergence warning in the reduced smoke test. Python compilation passed. Full integrated suite NOT RUN / NOT VERIFIED.
- No paper-scale BMPS tuning/evaluation, DQN training, DP sweep, benchmark seeds or confirmatory runs. No gate promotion. G0 OPEN; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 NOT FROZEN.

## v6.63 — DQN variant and exact-DP small-instance resource probe (2026-12-03)

A transparent vanilla replay-based DQN variant now implements the Callaway Bernoulli metalevel MDP, with all non-source-specified network/replay/optimizer choices exposed in configuration. The paper reports 5,000,000 training steps, but the main text does not uniquely specify the DQN implementation details; v6.63 is not claimed as exact author-code reproduction. One k=2/h=6, 5,000-step, 500-episode development smoke produced mean realized return 0.587924 (SE 0.011727) versus exact-DP value 0.590833; this is one-seed smoke evidence only, not convergence or inferential comparison. Exact-DP resource probe covered only k=2..5 and h=4/6/8; largest measured case k=5/h=8 visited 19,448 states, 0.2366s, 3,570,872 bytes Python-traced peak. No h=25 DP sweep or paper-scale DQN training was run. No gate promotion: G0 OPEN; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 NOT FROZEN. Full integrated suite NOT VERIFIED; no confirmatory seeds or runs.


## v6.64 update — DQN metric and matched-resource protocol (2026-12-03)

- Source-audited Callaway et al. (2018) Section 4.2. The paper reports k=2..5, 25 total metalevel actions, lambda range 1e-4..1e-1, BMPS 10 x 1,000 training episodes, five shortlisted weights with 5,000 additional evaluation episodes (per-candidate versus total interpretation not explicit in inspected prose), DQN 5,000,000 steps, and 2,000 test episodes per condition. Exact discrete lambda vector and DQN architecture/optimizer/replay/exploration settings remain unresolved.
- Confirmed the visible author GitHub repository found in search belongs to a later simple-choice/fixation paper, not the 2018 Bernoulli multi-option benchmark. v6.63 DQN remains a transparent variant.
- Corrected DQN evaluation reporting by adding the paper-defined posterior-expected terminal score while preserving legacy latent selected-arm value fields. Historical v6.63 result was not rewritten.
- Added strict vector-valued resource accounting with common test episode/seed block, hardware/software fingerprint, shared caps, timing consistency, and separate equal-simulation/equal-wallclock/joint-cap modes. Synthetic contract tests only.
- Active BMPS/DQN/DP targeted tests: 57 passed with one existing sklearn GP convergence warning. Python compilation and JSON validation passed. Full integrated suite NOT RUN / NOT VERIFIED.
- No paper-scale training, BMPS tuning, full-grid evaluation, h=25 DP sweep, new benchmark experiment, confirmatory seeds or confirmatory runs. No gate promotion. G0 OPEN; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 NOT FROZEN.


## v6.65 — BMPS formula-fidelity audit (2026-12-03)

- Formula-level audit supports structural alignment of the active multi-option Beta-Bernoulli BMPS code with the Callaway et al. definitions for VOI1, global VPI, one-hot VPI-sub, linear VOC, constrained weights and direct policy search. Scope is the independent Beta-Bernoulli multi-option benchmark only; author-code parity is not established.
- Added independent quadrature and Monte Carlo-SE validation tests. Focused BMPS suite: 40 passed; one existing sklearn GP convergence warning. Full integrated suite NOT RUN / NOT VERIFIED.
- GP/EI settings, initial BO design and MC sample count remain implementation choices. Exact discrete cost vector and shortlist 5,000-episode interpretation remain unresolved.
- No paper-scale or confirmatory runs; no gate promotion. G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.


## v6.66 BMPS execution preflight update — 2026-12-03

No gate changed. The shortlist 5,000-episode wording remains unresolved and is now bracketed by two declared sensitivity variants. The GP/EI configuration is recorded as an AETHER implementation variant, not author configuration. Matched-resource eligibility now requires exact test-seed and evaluation-world manifest hashes. All checks are synthetic software-contract tests; no method resource parity or paper-scale experiment has been demonstrated. G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

## v6.67 BMPS horizon-25 exact-DP feasibility note — 2026-12-03

Exact count-state cardinality at k=2..5 and h=25 is analytically established as 20,475; 593,775; 10,518,300; and 131,128,140. The current Python exact-DP implementation's k=5,h=25 runtime/memory is not measured; a single-point extrapolation is a planning warning only. No exact-DP h=25 run, benchmark or gate evidence was generated. Gate state remains unchanged: G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

## v6.68 — baseline execution instrumentation (2026-12-03)

Added explicit measurement adapters for greedy/Thompson/KG/IDS/V-IDS, BMPS multi-option decisions and episodes, exact DP, and the DQN implementation variant. Method-specific counters are recorded in the vector resource ledger; posterior MC draws count scalar Beta variates, and DP state counts are taken from the actual solver result. Peak RSS/GPU memory are intentionally left unmeasured until isolated-process instrumentation is available. BO/tuning workloads remain uninstrumented. This is a development instrumentation increment only; it does not certify canonical fidelity, matched-resource parity, or any scientific gate. No gate promotion. G0 OPEN; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 NOT FROZEN.

## v6.69 — isolated resources and BMPS tuning instrumentation (2026-12-03)

Added a fresh-worker subprocess measurement harness for direct-child wall time, POSIX CPU and peak RSS, and BMPS BO/budget-protocol accounting for objective vectors, development/shortlist/test episodes, feature-MC variates and decision counts. GPU memory remains missing; detached descendants are not guaranteed; BMPS module-global wrappers are process-local and not thread-safe for concurrent calls. The tuning-time residual includes GP/orchestration overhead and is not a GP-only profile. Synthetic smoke/regression tests only: 43 passed; full integrated suite NOT RUN / NOT VERIFIED. No paper-scale/confirmatory work and no gate promotion. G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.


## v6.70 — resource sampling and native search-unit amendment (2026-12-03)
Added optional sampled process-tree RSS and NVML GPU allocation measurements, plus distinct native counters for VOC computations and BAMCP/UCT search simulations and expanded nodes. Unlike units remain separate; missing GPU data is null. Synthetic parity preflight is an eligibility check only. Targeted tests: 66 passed; full suite NOT RUN / NOT VERIFIED. No benchmark-scale or confirmatory runs; no gate promotion. See `current/v6.2/docs/review/AETHER_v6_70_Resource_Measurement_Contract.json`.

## v6.71–v6.72 resource-contract audit and correction (2026-12-03)

v6.71 identified a synthetic false-eligibility path in the v6.70 comparison preflight: caller-selected counter fields could mislabel VOC computations as search simulations. v6.72 adds paired native-work unit/count metadata and enforces known adapter identities. Heterogeneous VOC/BAMCP/UCT native units remain reportable under equal-wallclock comparisons but are not scalarized; equal-simulation and joint-cap require homogeneous declared units and a shared native-work cap. Targeted tests: 41 passed; full integrated suite NOT RUN / NOT VERIFIED. No experiments or gate promotions. G0 OPEN; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 NOT FROZEN.


## v6.73–v6.74 — remaining baseline resource semantics (2026-12-03)
v6.73 source audit found unmeasured generic counters defaulted to zero and native-unit metadata was absent for several adapters. v6.74 changes unknown counters to `None` and adds method-specific, identity-bound units for greedy, Thompson, IDS/V-IDS, KG, BMPS, exact DP, and DQN variants. Native units remain heterogeneous; no scalarization or gate promotion. No benchmark-scale or confirmatory runs. G0 OPEN; G1 NOT PASSED; G2/G3/G5 OPEN/incomplete or not demonstrated; G4 OPEN/NOT PASSED; G6 NOT FROZEN.

## v6.75–v6.76 resource-harness audit and phase-accounting repair (2026-12-03)

v6.75 found phase mislabelling, merged BMPS validation/test duration, incomplete process-group cleanup, insufficient measurement provenance, missing safe phase aggregation, and a heterogeneous-native-unit guard gap for method-specific caps. v6.76 implements phase-aware records, validation/test separation, POSIX process-group cleanup, explicit measurement provenance, strict aggregation with independently measured whole-pipeline wall time, and full method-specific counter/cap guarding. Targeted software tests only: 53 passed; full integrated suite NOT RUN / NOT VERIFIED. No experiments, seeds, confirmatory runs, or gate promotions. G0 OPEN; G1 NOT PASSED; G2 OPEN/incomplete; G3 OPEN/not demonstrated; G4 OPEN/not passed; G5 OPEN/incomplete; G6 NOT FROZEN.


## v6.77–v6.78 resource pipeline coverage and assembly (2026-12-03)

The comparator pipeline audit found no direct instrumentation imports in the 33 active experiment scripts. v6.78 adds a fail-closed sequential recorder/assembly contract and corrects DQN training phase labeling, but the scripts remain unwired. This is a software instrumentation improvement only; it does not establish matched-resource parity or close G4. No gate promotions. G0 OPEN; G1 NOT PASSED; G2 OPEN/incomplete; G3 OPEN/not demonstrated; G4 OPEN/not passed; G5 OPEN/incomplete; G6 NOT FROZEN.

## 2026-12-03 — v6.79/v6.80 resource-pipeline infrastructure update

No gate status changed. v6.80 adds a callback-based pipeline runner and focused software-contract tests only; it does not establish canonical baseline fidelity, matched-resource parity, independent review, or confirmatory evidence. Production family-specific orchestration remains outstanding. G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.


## 2026-12-04 — v6.81/v6.82 comparator-family integration

v6.81 audited the real comparator APIs and exposed a repeated-phase aggregation defect. v6.82 repaired that software defect and integrated only the Bayesian bandit episode family (greedy, Thompson, KG, IDS, V-IDS) through the common runner. Focused software regression suite: 60 passed; full integrated suite NOT RUN / NOT VERIFIED. This does not establish matched-resource parity, baseline fidelity beyond exact episode-semantic equivalence to the existing bandit implementation, or any scientific gate. No experiments, new seeds, confirmatory runs or gate promotions. G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.


## 2026-12-04 — v6.83–v6.86 VOC integration checkpoint

Development software integration only. Static/dynamic Gaussian-tree VOC adapter added and compared against legacy outputs on fixed development fixtures. Conditional phase execution added for early stopping. No benchmark-scale or confirmatory runs; no gate promotion. G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.


## 2026-12-04 — v6.87–v6.89 BAMCP/UCT checkpoint

Development software audit/integration only. UCT duplicate edge-reward backup repaired; BAMCP Arena, BAMCP Chain and generic finite-horizon UCT search-call adapters added. Selected regression tests passed; isolated resource-harness suite remains unverified and full suite not run. No benchmark-scale or confirmatory runs; no gate promotion. G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.


## 2026-12-04 — v6.92–v6.93 software checkpoint (no gate change)

Exact-DP state-cap hardening and DQN training/evaluation pipeline instrumentation are software-contract work only. Selected suite: 167 passed; full integrated suite NOT VERIFIED. No confirmatory or benchmark-scale runs, no new seed manifest authorization, and no gate promotion. G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.


## v6.94–v6.96 software checkpoint — 2026-12-04

No gate status changed. Exact-DP recursive state-cap enforcement, root-action output and independent small-instance oracle tests are software correctness work. DQN schema-v2 resumable checkpoints and deterministic CPU split-run tests are software lifecycle work. Selected suite: 164 passed; full integrated suite NOT VERIFIED. No confirmatory evidence, benchmark-scale experiment, tuning campaign or independent human review was added. G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

## v7.03–v7.05 engineering-only checkpoint (2026-12-04)

No scientific gate status changed. A POSIX-fork whole-adapter isolation wrapper and DQN checkpoint setup/logging phase accounting were added. Comparator-family-specific migration remains outstanding; full suite NOT VERIFIED (three partitions timed out). No benchmark-scale or confirmatory evidence, independent review, or gate promotion was added. G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.


## v7.08 checkpoint note (2026-12-04)
No G0–G6 gate status or criterion changed in v7.06–v7.08. Spawn-worker integration and two family parity fixtures are software/infrastructure evidence only; they do not constitute independent review, confirmatory experiment evidence, or a gate pass.

## v7.09–v7.11 infrastructure note (2026-12-04)

No gate criterion or status changed. All registered comparator-family spawn parity fixtures now pass on development inputs; DQN coverage is CPU-only and uses an explicit serializable worker specification. Full software suite at the main batch revision: 545 passed, 4 warnings; final validation-only micro-revision received 13 focused passes but did not complete a full rerun. This does not establish independent review, confirmatory results, baseline author-code fidelity, common objective parity, or matched-resource parity. Native work units remain heterogeneous. G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.

## v7.12–v7.14 infrastructure note (2026-12-04)

No gate criterion or status changed. Worker-result checksum validation, two deterministic repeated-run fixtures, lifecycle phase-coverage declarations, and pairwise eligibility preflight are software/infrastructure evidence only. The final v7.14 full suite was not rerun. No confirmatory results, independent human review, baseline fidelity proof, or matched-resource parity was added. G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.


## v7.30 engineering-only note (2026-12-04)

No gate criterion or status changed. Source audit expanded from 15 RNG-bearing files to all 33 experiment Python scripts and fixed negation-related false positives in confirmatory-language reporting. Seven-family draft-contract preflight rejection and checksum-tamper regressions were added. Full integrated software suite: 688 passed, 0 failed, 0 skipped, one existing scikit-learn convergence warning. No confirmatory experiments, seed allocation, tuning, independent human review, or gate promotion. G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN.


## v7.33 engineering evidence update — no scientific gate promotion

Static experiment-to-adapter import graph, completed-record contract identity checks, lifecycle phase source/runtime checks, and converted-work evidence-path validation were expanded in v7.31–v7.33. The full software suite passed (717 tests), but this does not establish scientific comparator fidelity or cost-model validity. The 33 current Python experiment scripts do not statically resolve to the registered family adapter entrypoints; many directly call lower-level algorithms, and dynamic/external launch paths remain possible. BMPS phase names are dynamically dispatched and need persisted runtime phase traces. Converted-work v1 remains legacy digest-only; v2 binds artifact paths and optional SHA verification but human review independence remains unverified. G0 OPEN; G1 NOT PASSED; G2 OPEN/INCOMPLETE; G3 OPEN/NOT DEMONSTRATED; G4 OPEN/NOT PASSED; G5 OPEN/INCOMPLETE; G6 NOT FROZEN. No confirmatory seeds, experiments, tuning or gate promotions.


## Current v6.2 update — v7.59–v7.63 canonical reproduction start (2026-12-05)

No scientific gate promoted. A source-grounded comparator reproduction registry and a separate independent-Normal KG policy development diagnostic were added. The broader comparator-reproduction regression set passed 129 tests; 802 tests collect, but the full suite was not run to completion. This is development-only evidence, not paper-scale replication. G0 remains awaiting qualified independent human review; G1 NOT PASSED; G2 incomplete; G3 not demonstrated; G4 open/not passed pending canonical task/policy reproduction and independent sign-off; G5 incomplete; G6 not frozen. No confirmatory seeds/runs, tuning campaign or paper drafting.
