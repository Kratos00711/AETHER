# TRIAGE P4 — THINK router implementation and development validation

## Implemented scope
P4 adds a contextual Dirichlet opponent model for Arena-N, EVPI and finite
computational-regret estimates, CRR, a one-batch myopic KG/VOC THINK index, and
both cost-penalised and budget-constrained stopping modes. The router returns
ACT after THINK; PROBE remains deferred to P6.

## Safety and correctness
- Simulation cost is charged as `batch_size` for the selected root action.
- A batch is started only if the full batch fits the remaining hard budget.
- If the budget cannot fund one batch, posterior-predictive greedy fallback
  occurs with zero simulations and an explicit reason.
- Same seed/configuration is deterministic.
- THINK index is an action-specific Monte-Carlo knowledge-gradient estimate
  per simulation; the router discounts it by CRR. The tested index decreases
  as rollout counts increase.
- EVPI and R_comp are estimated separately; CRR is reported as a ratio of
  these estimates. The KG/VOC index is a Monte-Carlo myopic heuristic, not
  an exact Bayes-optimal value of computation.

## Development-only comparison

A paired pilot was run on 12 policies × 6 development seeds × 6 decisions.
P4 uses a per-decision cap of 48 simulations and can stop early when the
CRR-discounted action-specific KG index reaches zero. B5/B6 use 48 simulations
per decision.

| Method | Mean cumulative reward | Mean simulations/run |
|---|---:|---:|
| P4 THINK | 2.6319 | 71.19 |
| B5 KG/simple-regret | 2.9097 | 288.00 |
| B6 entropy threshold | 3.5000 | 288.00 |

Paired results (72 policy-seed pairs; bootstrap CI uses 10,000 resamples):

- P4 minus B5: mean **-0.2778**, 95% paired bootstrap CI **[-1.6389, 1.0208]**,
  Wilcoxon signed-rank p = **0.9356**; P4 wins 48.61% of pairs.
- P4 minus B6: mean **-0.8681**, 95% paired bootstrap CI **[-2.2917, 0.5903]**,
  Wilcoxon signed-rank p = **0.2167**; P4 wins 37.50% of pairs.

P4 used approximately **75% fewer simulations per run** than B5/B6. Its reward
was close to B5 but lower than B6 in this pilot. Neither paired comparison is
statistically distinguishable from zero.

## Gate interpretation

P4 is compute-frugal in this pilot, but it has lower mean reward than both B5
and B6. Both paired confidence intervals include zero and neither Wilcoxon
comparison is significant. The P4 reward-superiority gate is **not passed**.
At the time, lower simulation use was tentatively attributed to CRR-discounted
KG stopping. Follow-up inspection established that this pilot used
`budget_constrained` mode, where any positive CRR multiplier leaves the
positivity stopping test unchanged. Therefore this pilot did not isolate CRR
magnitude, and the earlier attribution is withdrawn as a causal explanation.
The corrected cost-penalised ablation is documented in the development
investigation report. The P4 implementation and hard-budget gate pass;
the performance outcome is recorded as a negative/mixed finding, with no
superiority claim. Any further threshold or estimator changes must be
evaluated on development data and frozen before test runs.

## Reproduction
Run `python -m triage.experiments.run_phase4_think_validation` for the
preconfigured development study. The checked-in pilot result uses 6 seeds per
policy and 6 decisions per run, with all raw paired records in
`results/phase4_think/P4_THINK_DEV_RESULTS.json`.


## Controlled development investigation addendum — 28 November 2026

The earlier pilot used `budget_constrained` mode, where CRR magnitude does not
affect the positive-index stop condition when CRR is nonzero. The prior
underinvestment explanation that attributed the pilot outcome to CRR discount
was therefore not isolated by that experiment. A corrected cost-penalised
investigation now varies CRR power, exact-vs-MC KG, and λ on paired development
seeds. Its no-CRR variant was worse than the CRR-MC reference after Holm
adjustment, exact KG and MC KG were similar, and λ sensitivity was
inconclusive. The B5/B6 comparisons still do not establish P4 superiority.
See `PHASE4_DEVELOPMENT_INVESTIGATION_REPORT.md`.
