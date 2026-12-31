# AETHER v7.69–v7.73 — Canonical BAMCP benchmark-domain expansion

**Date:** 5 December 2026  
**Active branch:** `current/v6.2`  
**Parent:** v7.68  
**Classification:** development engineering and source-protocol reconstruction only; no confirmatory execution or gate promotion.

## v7.69 — Double-loop source-protocol contract

Added `src/aether_v6/bamcp_double_loop_paper_protocol_v769.py` and a bounded development runner `experiments/run_bamcp_double_loop_protocol_sweep_v769.py`.

Source-grounded values from Guez, Silver & Dayan (2013), Section 4.1 and Appendix B:
- gamma 0.95; 1,000 real environment steps;
- BAMCP simulation-count range 10–10,000;
- rollout policy epsilon 0.5;
- UCT exploration constant c=3;
- root sampling, lazy sampling and rollout learning;
- planning-time budget 0.25 seconds per environment step.

The runner accepts fixed simulation count and records per-decision time and undiscounted return. Its default is deliberately a 10-step development smoke, not the 1,000-step paper horizon. The development smoke used 10 simulations and 10 steps; mean plan time was 5.971 ms, p95 6.322 ms, and undiscounted return 1. This does not reproduce the paper's multi-run 387.6 ± 1.5 result. The Python planner's Q-learning rate 0.1 and depth cap 256 remain explicit AETHER settings because the source does not specify these exact implementation values. Author C++ parity remains unestablished.

## v7.70 — Grid5/Grid10 true-environment adapters

Added `src/aether_v6/bamcp_grid_domains_v770.py`.

From Guez et al. (2013), Section 4.1:
- Grid5: 5×5, start/reset corner, reward corner diagonally opposite, p_failure=0.2, 1,000 steps;
- Grid10: 10×10 analog, 2,000 steps;
- gamma 0.95 and four cardinal actions.

Operationalization in this adapter: an action failure leaves the agent in the same cell; entering the reward corner pays 1 and immediately returns to the start. The exact failure transition and reward/reset mechanics must still be checked against the authors' source code. The paper does not provide a full transition table in the main text. The benchmark's Sparse Dirichlet-Multinomial prior family is not silently replaced by the flat Dirichlet.

## v7.71 — Sparse Dirichlet-Multinomial implementation

Added `src/aether_v6/sparse_dirichlet_prior_v771.py`:
- exact support-size posterior and one-step predictive probabilities for the Friedman–Singer sparse multinomial with caller-supplied P(K=k);
- posterior support sampling and Dirichlet row sampling;
- a separately named Strens-restricted sparse-support sampler, which fixes support size to observed distinct successors plus one novel successor (capped by category count) and uses a uniform-simplex Dirichlet by default.

Critical source boundary: Guez et al. identify the Friedman–Singer sparse prior but do not state the exact support-size hyperprior used in their C++ benchmark implementation. Therefore the general sampler requires an explicit support-size prior and does not invent the author's setting. The Strens-restricted sampler is an independently documented variant and is not asserted to equal Guez's C++ prior configuration.

## v7.72 — Dearden's Maze figure and transition model

Added `src/aether_v6/deardens_maze_v772.py` from Strens (2000), Figure 3 and Section 6.1, cross-referenced with Guez et al. (2013), Figure 9(b) and Section 4.1.

Figure transcription:
- 6 rows × 7 columns;
- 9 blocked cells, 33 walkable locations;
- start at top-left `(0,0)`, goal at top-right `(0,6)`;
- flags at `(0,2)`, `(4,6)`, `(5,0)`;
- 33 locations × 8 possible flag masks = 264 encoded states;
- 20,000 real steps; gamma 0.95.

Strens describes four cardinal actions, wall collisions as no movement, a 0.1 probability of slipping to a perpendicular direction, and reward equal to the number of flags on reaching the goal followed by immediate reset to start. The implementation splits the 0.1 slip mass symmetrically into 0.05 for each perpendicular direction; this is an explicit operationalization because the prose does not specify the split between the two perpendicular directions. The figure-map connectivity check reaches all 33 cells. The exact prior configuration and author C++ transition sampler still require source-code parity checks.

## v7.73 — Integrated protocol and audit

Added `src/aether_v6/bamcp_benchmark_protocol_v773.py`, `tools/audit_bamcp_canonical_domains_v773.py`, and `diagnostics/BAMCP_CANONICAL_DOMAIN_AUDIT_v773.json`. The audit preserves source-derived facts, AETHER operationalizations, published Table 1 outcomes, and unresolved reproduction blockers separately.

Published Guez et al. Table 1 BAMCP reference summaries (mean ± reported interval): Double-loop 387.6 ± 1.5; Grid5 72.9 ± 3; Grid10 32.7 ± 3; Dearden's Maze 965.2 ± 73. These are reference values only; no AETHER reproduction claim is made.

## Validation performed

- Focused canonical domain / prior / protocol tests: 13 passed.
- Existing Double-loop domain, planner, prior, development, source-map and exact-oracle regression set: 54 passed before the two additional Maze transition tests; rerun totals recorded in current status.
- Development Double-loop protocol smoke: 10 steps, 10 simulations/decision, no confirmatory seeds.
- Python compileall passed; AST and JSON parsing results recorded in `CURRENT_STATUS_v7_73.md`.

## Remaining blockers

1. Recover and inspect the author's C++ implementation and exact sparse-support prior settings.
2. Reproduce the complete Double-loop planning-time/simulation sweep and multiple-run return distribution.
3. Confirm Grid5/Grid10 failure/reset semantics and reproduce their published 1-second/step curves.
4. Validate Maze map, slip distribution and sparse prior against original source code; reproduce the 1.5-second/step planning curve.
5. Implement/verify SBOSS, BEB and BFS3 under source-matched protocols before comparing to published values.
6. Obtain independent human review for G0/G4; internal checks do not substitute for external sign-off.

No confirmatory seeds, confirmatory experiments, tuning campaign, gate promotions, or paper drafting were performed. Track B v4 remains frozen and historical P0–P11 / Track A evidence remains untouched.

## Primary references consulted

- Guez, A., Silver, D., & Dayan, P. (2013). *Scalable and Efficient Bayes-Adaptive Reinforcement Learning Based on Monte-Carlo Tree Search*. Journal of Artificial Intelligence Research, 48, 841–883. https://www.gatsby.ucl.ac.uk/~dayan/papers/guez_jair2013.pdf
- Strens, M. (2000). *A Bayesian Framework for Reinforcement Learning*. ICML 2000, pp. 943–950. https://www.ece.uvic.ca/~bctill/papers/learning/Strens_2000.pdf
- Friedman, N., & Singer, Y. (1999). *Efficient Bayesian Parameter Estimation in Large Discrete Domains*. NeurIPS. https://proceedings.neurips.cc/paper_files/paper/1998/file/962e56a8a0b0420d87272a682bfd1e53-Paper.pdf
- Dearden, R., Friedman, N., & Russell, S. (1998). *Bayesian Q-learning*. AAAI 1998, pp. 761–768. https://ai.stanford.edu/~nir/Papers/DFR1.pdf
