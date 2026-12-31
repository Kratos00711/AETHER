# AETHER owner decision record — 28 November 2026

**Project:** AETHER  
**Framework:** TRIAGE — Think, Probe, or Act  
**Authority:** owner-approved decisions in the project conversation on 28 November 2026  
**Master plan:** `source/TRIAGE_Master_Plan_v1.md` remains byte-identical and unchanged.

This record formalizes the owner's approval of the CRR convention, Arena-N KG estimator variant, P5 precision handling, and the additional P3/P4 development investigations. It supplements rather than rewrites the original master plan. All new empirical work described here uses development seeds only.

## D1. CRR edge-case convention — approved and implemented

Use the same operational convention in T1/P2 and Arena-N/P4:

\[
CRR_{op}=\frac{R_{comp}}{R_{comp}+\max(0,EVPI_{raw})}.
\]

- Preserve raw EVPI for diagnostics.
- Clip only negative finite-sample EVPI to zero for operational CRR and emit `negative_finite_sample_evpi_clipped`.
- Negative computational regret is an invalid estimator result and raises; it is not clipped.
- If both operational components are zero, return operational CRR=0 with `zero_total_regret`. This is an engineering fallback for an undefined mathematical 0/0 ratio.
- Otherwise calculate CRR from the operational components.

Implementation: `src/aether/estimators/uncertainty.py` is the shared helper; P4 imports `crr_diagnostics` rather than reimplementing edge handling. P5 obtains CRR through P4's shared decomposition.

## D2. KG estimator variant — approved and implemented

The canonical Arena-N KG is the Monte-Carlo estimate of one-batch expected improvement in the best posterior-predictive sample-mean action value, under the posterior-predictive categorical outcome distribution. The Gaussian closed-form expression in the master plan remains a reference/approximation; equivalence is not claimed.

An exact enumerator for the same finite-batch sample-mean estimator is implemented for batch sizes up to six. It is used as a small-instance validation/reference path. It is **not** a full Bayesian posterior-update KG and does not establish equivalence to the Gaussian formula.

The exact-vs-MC calibration is recorded in `results/phase4/P4_DEVELOPMENT_INVESTIGATION.json` and `docs/phase4/PHASE4_DEVELOPMENT_INVESTIGATION_REPORT.md`. P5 exposes the exact option through its allocator API, but historical P5 results remain the MC configuration that generated them.

## D3. P5 precision — approved secondary absolute precision rule

Retain the original relative target (95% CI half-width ≤ 10% of observed effect) in the historical report. It remains unmet at N=4 and N=16. For practical development-stage precision qualification, add a secondary absolute target:

- Normalize regret differences by the Arena-N payoff range, 7 (= 4 − (−3)).
- Require a 95% paired-bootstrap CI half-width ≤ 0.01 normalized regret units (0.07 raw payoff units).
- Use the conservative half-width: the larger distance from the point estimate to either CI endpoint.
- Do not treat precision as evidence of a nonzero effect or superiority.

The existing P5 paired intervals meet this absolute target at all N. N=4 remains inconclusive because its CI includes zero. N=16 favours global over equal split in this development sample, but not reliably over per-agent adaptive allocation. No test seeds were used and no confirmatory claim is made.

The 0.02 normalized non-inferiority margin remains a separate hypothesis-decision margin, not a precision target; it is not applied to the P5 H3 comparison in this reanalysis.

## D4. P3 broader prediction-relevance experiment — completed

A development-only experiment now covers 12 policies × 8 state strata and 360 paired trajectories (30 seeds per policy). In the state grid, 86 policy-state cells selected different actions under the exact policy oracle and uniform model; all 86 favoured the oracle. Ten cells were ties where both selected the same action. The paired trajectory comparison favoured the oracle overall, although the mixed-stochastic policy's per-policy interval crosses zero. This is an exact-policy oracle benchmark, not a learned-predictor generalization result.

See `docs/phase3/PHASE3_BROADER_RELEVANCE_REPORT.md` and `results/phase3/P3_BROADER_RELEVANCE_RESULTS.json`.

## D5. P4 controlled THINK investigation — completed

A paired development investigation isolates CRR discount power, exact-vs-MC finite-batch KG, and the cost threshold λ, with B5/B6 comparisons. The investigation revealed that CRR discount magnitude does not affect the stop decision in budget-constrained mode when CRR is positive; the earlier pilot therefore did not isolate CRR's stopping effect. The corrected CRR ablation uses cost-penalised mode.

No P4 superiority claim is made. The no-CRR ablation was worse than the canonical CRR-MC reference in this development sample; exact KG and MC KG were similar; threshold sensitivity remains inconclusive. The λ=0.02 setting is an investigation reference, not a frozen protocol value.

See `docs/phase4/PHASE4_DEVELOPMENT_INVESTIGATION_REPORT.md` and `results/phase4/P4_DEVELOPMENT_INVESTIGATION.json`.

## D6. P5 KG-noise sensitivity — completed as a small development pilot

A paired N=4 pilot compared MC32 with exact batch-size-four KG on five scenario seeds per policy, four policies and eight decision epochs. Simulation budgets were preserved. Exact enumeration was substantially slower (about 2.00 s vs 0.060 s per global allocator run in this environment), while paired regret intervals were wide and included zero. This is not enough to choose a new P5 estimator. Historical P5 results remain MC32; future sensitivity should include MC128/256 and larger-N subsets. See `docs/phase5/P5_KG_ESTIMATOR_SENSITIVITY_REPORT.md`.

## D7. Protocol and data boundaries

- Frozen test seeds remain untouched.
- The preregistration remains a draft; no preregistration freeze is implied.
- The authoritative master plan is not modified.
- Historical P5 result chunks are immutable. The exact fixed-budget source snapshot is retained under `archive/phase5_source_snapshot/`; the historical wall-clock runner's source hash is recorded, but its exact source file was not retained in the original artifacts.
- Development findings can inform a future preregistration but cannot be used to tune on or make claims about the frozen test set.

## D8. P6 PROBE implementation interpretation and evidence boundary

P6 implements the master-plan PROBE rule on the approved T1 contextual-Dirichlet
model. The observation is action-conditioned: selecting action/context `p`
selects posterior row `theta[p]`, and observing response `b` reweights posterior
particles by `theta[p,b]`. If effective sample size falls below `M/4`, the
implementation draws fresh samples from the conjugate posterior after that
response.

`H_eff` counts only decisions after the current probe action and is capped by
the number of such future decisions. The development configuration uses a
uniform context-frequency proxy of 1/3 and reports scale sensitivity. This is a
bounded implementation of the stated heuristic, not a learned reuse model.

The P6 probe-value Q uses the exact one-step conditional `Q_a(theta)` convention
from the T1 P2 estimator. It is not silently described as the multi-step
fixed-continuation value. B8 is a compact posterior-sampling MCTS baseline with
a posterior-mean greedy rollout and robust-child root recommendation; its
current 256-simulation budget is not claimed to be a fully calibrated reference
implementation.

The 64-seed P6 run is development-only. It measures paired regret against the
exact T1 DP and reports EVPI/H_eff routing associations. All PROBE regret
intervals include zero, so no regret-superiority claim is made. The P6 API is
T1-specific; it is not yet connected to Arena-N/P5. These are implementation
and reporting boundaries, not changes to the frozen hypothesis, metric,
environment, margin or test-seed protocol.

See `docs/phase6/P6_PROBE_DEVELOPMENT_REPORT.md`,
`results/phase6/P6_PROBE_DEVELOPMENT_RESULTS.json`, and
`docs/PHASE0-6_SYNC_AUDIT.md`.
