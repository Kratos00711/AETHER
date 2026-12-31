# G3 — Allocator headroom gate, design v2

**Date:** 30 November 2026  
**Status:** **PASSED as a development-only oracle headroom gate.** This does not validate a learned allocator and does not authorize confirmatory work because G1 is closed as no-go and G4 is incomplete.

## Predeclared condition

`delta_head = 0.01` macro-averaged normalized return improvement over equal split at a fixed total budget of 96 posterior-sampled rollouts per decision across six agents. The paired 95% root-cluster bootstrap interval must exclude zero favorably. This condition and the design below were added to `gate_spec.md` before the run.

## Design

- Six heterogeneous Arena-Deep v3 DAG agents; horizons 4–7, 2–3 contexts, different graph structures and stakes.
- Candidate per-agent budgets: 8, 16, 32; exactly 76 feasible six-agent allocations sum to 96.
- Equal split: 16 each.
- Oracle: for each latent-world root, compute exact conditional expected episode return for each agent under each fixed-budget public-state posterior-sampled policy; choose the feasible allocation maximizing the sum of per-agent normalized conditional returns. The latent parameter is visible to the allocator only, never to any agent planner.
- Policy evaluation is exact expectation over episode outcome branches conditional on the sampled latent world; no single realized episode return is used as a policy-value estimate.
- 64 fresh independent development roots; two latent-world replicates nested within each root; paired root-cluster bootstrap, 10,000 replicates.
- Normalization is each agent's declared per-step payoff range times horizon; aggregate is an equal-weight macro-average.

## Result

From `results/trackB/dev/g3_exact_oracle_v2.json`:

| Statistic | Result |
|---|---:|
| Mean normalized regret reduction | **0.014686** |
| Paired 95% root-cluster bootstrap CI | **[0.012549, 0.016846]** |
| Predeclared margin | 0.010000 |
| Positive roots | 64/64 |
| Root-clustered SE | 0.001098 |
| Runtime | 27.88 s |

Both the point estimate exceeds 0.01 and the lower confidence endpoint is above zero. **G3 passes its stated development oracle-headroom criterion.**

## Interpretation and limitations

This is a privileged upper-bound test: the oracle knows the latent world and exact conditional value curves when allocating. It demonstrates headroom in this six-agent synthetic family; it does not show that an estimated, implementable allocator can recover the gain. The two latent-world replications are nested within each of 64 independent roots and are not treated as 128 independent clusters. The result is development-only and must not be described as confirmatory or as proof that TB-H3/TB-H4 will pass.

An earlier 64-root exact-conditional run produced a similar exploratory signal but was not preregistered before execution; it is retained separately as exploratory and is not pooled with this gate result. The original 12-root flat root-action pilot and the later 40-root rollout-count diagnostic are also not pooled.
