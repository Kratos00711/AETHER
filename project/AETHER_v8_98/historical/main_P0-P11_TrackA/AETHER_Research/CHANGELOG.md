# Changelog

## 1.8.0 — P8/P9 confirmatory integration — 29 November 2026

- Added a versioned E1–E7 operationalization supplement because the frozen master plan names E1–E7 but does not individually define their IDs, sample sizes, and primary statistical tests.
- Added a P8 seed-family retirement record after reduced dry-run smoke tests touched the initial candidate roots; generated a fresh, disjoint confirmatory seed family for the freeze.
- Added frozen preregistration, explicit seed manifest, config/source hashes, Git tag gate, and a one-shot P9 runner that refuses seed replay.
- Added a one-step Dirichlet information-directed sampling (IDS) baseline for the T1 benchmark.
- Added a common-random-number on/off estimator ablation and enabled the preregistered posterior sample-count sensitivity down to M=4 without changing the historical default M=256.
- Added four confirmatory-only Arena-N policies absent from P0–P7 development policy libraries.
- Added E1–E7 runners for estimator calibration, THINK baselines, shared-budget allocation, PROBE/IDS/BAMCP, CRR predictive index, shift handling, and ablations.
- Added recovery-time seed-cluster confidence intervals, stratified paired bootstrap for H2, equal-simulation/equal-wall-clock separation, and held-out policy/regime splits.
- Preserved all P0–P7 raw development results and the frozen master plan. Confirmatory results are generated only after the P8 Git freeze tag exists.
- P9 E1 and E2 confirmatory runs completed; H1 estimator-RMSE tolerance and H2 non-inferiority did not pass. E3's original seed family was retired after a runtime interruption. Amendment 1 was also retired before output after a sample-size audit; amendment 2 used a third fresh seed family and restored the historical P5 precision-qualified counts.
- P9 E3–E7 completed under the frozen protocol and documented E3 amendment 2. E3 original and amendment-1 seed streams were retired without replay; amendment 2 restored historical P5 precision-qualified counts. All H1–H5 primary gates fail; E6 forgetting is positive in the tested synthetic shift regimes while BOCPD detects no shifts.
- Added P10 cross-phase analysis, machine-readable claim ledger, Pareto/phase-diagram data and figures.
- Added P11 related-work, novelty and naming audit; TRIAGE has a direct 2026 name collision and the current evidence does not support a full algorithm-superiority claim.

## 1.7.1 — P0–P7 synchronization audit corrections — 29 November 2026

- Corrected the P7 oracle-known-shift description: it is a privileged-information reference, not a theoretical performance upper bound.
- Clarified P7 recovery table labels: recovery medians are conditional on recovered events, and the changepoint column reports the mean of event-wise maxima.
- Documented that recovery-time/status summaries are descriptive point estimates without bootstrap intervals; cumulative-regret outcomes retain paired 95% intervals, and any confirmatory recovery inference must be frozen at P8.
- Corrected the historical P7 readiness handoff wording so its 28 November status is not presented as current.
- Corrected the README's stale P6 note: the multi-episode Arena-N evaluation is complete; end-to-end combined compute timing remains open.
- Re-ran the P7 development runner; raw numerical results were bit-identical to the prior 1.7.0 run. Updated source/config provenance hashes and release manifests.
- Preserved the frozen master plan and all P0–P7 historical experiment data; no P8/P9 test seeds were accessed.

## 1.7.0 — P7 shift-handling development validation — 29 November 2026

- Added row-wise categorical Bayesian online changepoint detection with run-length posterior, predictive mixture, context isolation and reset tests.
- Added a paired 40-seed-per-regime P7 development experiment across abrupt full-model, abrupt single-context, gradual and scheduled strategy changes; compared no forgetting, λ={0.90,0.97,0.99}, BOCPD and an oracle-known-shift reset diagnostic.
- Added post-shift cumulative normalized regret, recovery-to-band delays, no-degradation and censored-recovery statuses, prequential NLL, changepoint detection delay and false-alarm reporting.
- Added a separate offline PROBE persistence-adjusted H_eff ablation; the P6 PROBE rule and historical results remain unchanged.
- P7 development recovery-measurement gate is met. Forgetting improved cumulative regret over no forgetting in all four synthetic regimes; BOCPD did not cross its predeclared alarm threshold, and the persistence ablation did not change routing in the sampled snapshots.
- Preserved the frozen master plan and all P0–P6 results. All P7 seeds are development-only; P8/P9 confirmatory test seeds remain untouched.

## 1.6.0 — P6 scientific validation and synchronization — 28 November 2026

- Added a 24-episode paired multi-agent Arena-N THINK→ACT vs THINK→PROBE→ACT development evaluation, with per-policy reward results, decision-normalized metrics, routing diagnostics and episode-cluster bootstrap intervals.
- Replaced the uniform H_eff context-frequency default in the validation path with per-policy frequencies calibrated from separate multi-agent THINK→ACT pilot episodes; added held-out action-frequency total-variation diagnostics.
- Corrected Arena-N posterior-model draw accounting to count all six sampled contexts per model batch, including ESS-triggered conjugate refreshes; added a regression test.
- Added B8 exact-T1-DP root-action regret calibration across 25 reachable belief states and three simulation budgets.
- Added ESS fallback stress validation, eight-agent deadline-overload fairness validation, age-based tie-breaking for equal-priority agents, and an explicit scheduler service order.
- Added `AgentRequest.service_age`, `ArenaN.last_served_tick`, and `AllocationResult.service_order`; urgency and deadline priority remain ahead of age-based tie-breaking.
- Preserved P0–P5 historical experiment outputs and the frozen master plan; all new experiment seeds are development-only.
- P6 development gate is met; no claim of equal-compute superiority, broad generalisation, or confirmatory test-seed validation is made.


## AETHER Phase 1 — 27 November 2026

- Preserved the original Phase 0 ZIP and its checksum as an immutable archive.
- Adopted AETHER as the current project name; historical Phase 0 records retain TRIAGE.
- Implemented T1 repeated-game simulation with three contextual Dirichlet response rows.
- Implemented exact finite-horizon Bayes-optimal top-down dynamic programming.
- Implemented an independent bottom-up count-state enumerator and exhaustive contingent-policy oracle for horizons up to two.
- Added configuration, specification, measured validation, test results, and 52 automated tests.
- No THINK/PROBE/ACT controller, CRR estimator, Arena-N or multi-agent scheduler is claimed as implemented.

## AETHER Phase 2 — 27 November 2026

- Implemented posterior parameter and exact conditional one-step action-value calculations.
- Added paired common-random-number rollout tables with retained per-model action covariance.
- Added plug-in and nested Monte Carlo EVPI diagnostics with an analytic posterior-mean baseline; the two-half calculation is documented as a replication check, not a distinct bias correction.
- Added posterior-predictive computational regret evaluated against exact posterior-mean Q values (not per-model clairvoyant regret).
- Added CRR domain guards; undefined or negative-component cases are not silently clipped.
- Added repeated-seed EVPI diagnostics, a 30-repeat-per-cell computational-regret grid, Phase 2 specification/report, and audit regression tests (69 total).
- Independent audit corrected the EVPI baseline, separated computational regret from clairvoyant regret, hardened integer/probability validation, and expanded the checksum coverage tests.
- EVPI reference remains high-sample numerical integration; no analytic EVPI integral or THINK/PROBE/ACT controller is claimed.
\n## 0.4.0 — Phase 3\n\n- Added multi-step fixed-continuation exact conditional Q recursion.\n- Added paired common-random-number multi-step rollout tables and covariance retention.\n- Added conditional rollout regret diagnostics and Phase 3 validation grid.\n
## 0.5.0 — Phase 4 statistical calibration

- Added held-out prior-predictive categorical forecast calibration: Brier score, log loss, top-label/classwise ECE, reliability bins, and episode-cluster bootstrap intervals.
- Added 90%/95% Dirichlet marginal credible-interval coverage checks.
- Added P2 one-step EVPI Monte-Carlo interval coverage against a high-draw numerical reference.
- Added P3 fixed-continuation held-out return prediction intervals and conditional-mean t-interval coverage.
- Added protocol, configuration, reproducible script, machine-readable results, CSV outputs, and metric unit tests.
- Explicitly limits claims to the stationary, correctly specified T1 prior-predictive setting and the Phase 3 fixed continuation policy.

## 0.5.1 — Cross-phase synchronization audit

- Updated the Phase 0–4 synchronization report and README to remove stale statements that Phase 4 calibration was absent.
- Made the Phase 4 YAML configuration the source of experiment settings, including P3 prior and horizons.
- Renamed the CI job to reflect Phase 0–4 coverage and included P3 calibration metrics in the script's console summary.
- Added automated checks for configuration-to-script wiring and report/result consistency.

## 1.0.0 — 2026-11-28

- Corrected phase mapping to the authoritative TRIAGE master plan.
- Added official P3 Arena-N, B0-B7 baselines, prediction-relevance validation, and deadline handling.
- Added official P4 decomposition-aware THINK router and development comparisons.
- Preserved prior T1 multi-step and statistical-calibration studies as supporting work, not as official P3/P4.

## 1.1.0 — AETHER Phase 5 — 2026-11-28

- Added the global max-heap shared-budget allocator driven by the P4 CRR-discounted THINK index.
- Added urgency/deadline-ordered minimum-batch service, cached/greedy fallback, explicit deadline-miss logging, and hard batch-budget enforcement.
- Added equal-split, entropy-proportional, per-agent adaptive equal-share/local-VOC, and round-robin allocation baselines.
- Added an Arena-N development N sweep at N={4,16,64,256}, paired seed records, decision-regret metrics, fairness, simulation counts and wall-clock telemetry.
- Added P5 unit/integration tests, phase specification, development report, P0–P5 synchronization audit, and CI validation entry point.
- Corrected project identity metadata: AETHER is the project; TRIAGE is the framework.
- Development result is mixed: improvement against fixed allocation baselines at N≥16 in the small pilot, but no consistent win against per-agent adaptive allocation. No superiority claim is made.


## 1.2.0 — AETHER P5 controlled-budget and sustained validation — 2026-11-28

- Corrected budget-constrained allocation to consume every available full simulation batch; cost-penalised mode retains its lambda stopping rule.
- Reused each agent's cached heap-entry KG action instead of recomputing the same index immediately before dispatch.
- Vectorised P4 decomposition rollouts and reduced temporary allocations in action-specific KG calculations without changing the estimator definitions.
- Made the per-agent adaptive equal-share baseline consume its exact assigned budget in the controlled-budget comparison.
- Expanded P5 development evaluation to at least 30 paired seeds per N and 30 sustained decision epochs, with deterministic repeated-episode resets and posterior carry-over.
- Replaced arithmetic seed offsets with a hierarchical NumPy `SeedSequence.spawn` tree for experiment, N regime, scenario, agent/episode and allocator streams; test-seed streams remain untouched.
- Refreshed EVPI, finite-rollout regret and CRR after each global allocation batch to match P4's dynamic THINK index.
- Matched the global and per-agent adaptive baselines on decomposition sample count, rollout count, KG Monte-Carlo sample count and exact simulation consumption.
- Added per-N paired bootstrap confidence intervals, paired Cohen's dz, Wilcoxon tests, Holm adjustment, and pilot-based precision estimates.
- Added a separate equal-wall-clock global-versus-equal-split experiment.
- Added per-agent diagnostics to investigate allocation concentration and the N=64 adaptive-baseline result.
- Frozen test seeds remain unused; no confirmatory superiority claim is made.


## 1.2.1 — P0–P5 synchronization and audit corrections

- Added a dated current-status supplement so the 27 Nov master-plan status snapshot remains preserved without appearing current.
- Marked older P0–P3/P0–P4 and P3/P4 correction reports as historical snapshots.
- Updated the risk register to reflect the measured H=8 T1 DP tractability and the scope-limited Arena-N prediction-relevance test.
- Recorded unresolved cross-phase CRR edge semantics, the Monte-Carlo KG implementation variant, EVPI split-sample scope, P5 deadline-stress and end-to-end timing limitations.
- Expanded the P0–P5 synchronization audit and added regression checks for current status, historical-document pointers, P5 provenance fallback, and release aggregation instructions.
- No algorithm, hypothesis, metric, environment rule, margin, seed protocol, or test-seed data was changed.


## 1.3.0 — approved estimator conventions and P3/P4 development investigations

- Standardized P2/P4 CRR edge handling through the shared diagnostic helper: raw EVPI preserved, operational EVPI clipped only when negative, negative computational regret rejected, and zero/zero flagged explicitly.
- Added exact finite-batch enumeration for the approved Arena-N posterior-predictive sample-mean KG estimator; exposed the exact reference option through P4 and P5 allocator APIs for batch sizes up to six.
- Added KG Monte-Carlo accuracy calibration against exact enumeration at batch sizes two and four.
- Added broader P3 state-conditional and paired trajectory prediction-relevance development experiment across 12 policies.
- Added controlled P4 cost-penalised CRR-power, exact-vs-MC KG, and lambda-threshold investigation; corrected the earlier interpretation of CRR effects in budget-constrained mode.
- Added P5 secondary absolute precision reanalysis while preserving the original relative-target result and historical P5 chunks.
- Added a paired N=4 P5 MC32-versus-exact-KG allocator sensitivity pilot; exact enumeration was much slower and the small-sample regret intervals remained inconclusive.
- Retained exact fixed-budget P5 source/config snapshot for provenance and added verification tooling.
- Added owner decision record and updated cross-phase status/risk documents. Frozen test seeds remain untouched; preregistration remains a draft.


## 1.4.0 — AETHER P6 PROBE — 2026-11-28

- Added the T1 PROBE rule using posterior likelihood reweighting and expected
  reduction in EVPI weighted by a capped future-context reuse horizon.
- Added the ESS diagnostic and conjugate posterior resampling fallback when
  ESS falls below M/4.
- Added the B8 BAMCP-style posterior-sampling MCTS baseline with a
  deterministic robust-child recommendation.
- Added a development-only P6 experiment with exact T1 Bayes-DP comparison,
  H_eff sensitivity, paired bootstrap intervals, routing quartiles, seed
  hierarchy, run ID, and source/config hashes.
- Added P6 unit and synchronization tests; updated package metadata, README,
  CI, current status, and cross-phase audit to P0–P6.
- P6 routing diagnostics increase across EVPI and H_eff quartiles in the
  development sample. All PROBE regret intervals include zero; no regret
  superiority is claimed. B8 is weak at the tested 256-simulation budget and
  requires further validation.
- The master plan remains byte-identical. Frozen test seeds remain untouched.


## 1.5.0 — Arena-N PROBE integration and P6 sensitivity — 2026-11-28

- Added a native Arena-N PROBE planner using its six-context/five-response
  Dirichlet posterior; T1 and Arena-N posterior shapes remain separate.
- Added an opt-in P5 global allocator THINK→PROBE→ACT route, preserving cached
  and greedy deadline fallbacks. Posterior-model draws and ESS/fallback counts
  are reported separately from rollout simulation counts.
- Extended B8 with posterior-mean, random and epsilon-greedy rollout choices,
  plus robust-child and max-mean root recommendations.
- Added a 32-seed development-only H_eff/B8 sensitivity pilot. Results remain
  inconclusive; no PROBE or B8 superiority claim is made.
- Added Arena-N planner, allocator-route, deadline-fallback and B8 option tests.
