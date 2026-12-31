# AETHER v7.59–v7.63 — Canonical Comparator Reproduction Start

**Active line:** `current/v6.2`  
**Classification:** development-only; no confirmatory execution, tuning campaign, or gate promotion.

## v7.59 — Source-grounded reproduction registry

Added `src/aether_v6/canonical_reproduction_registry_v759.py` and tests. The registry separates (1) source-reported task/protocol facts, (2) the current AETHER implementation, and (3) blocking gaps for BMPS, IDS/V-IDS, KG, Static/Dynamic VOC and BAMCP. It explicitly prohibits treating small toy references as paper-level empirical reproduction.

Source facts encoded include:
- BMPS Bernoulli metalevel probability task: 2–5 arms, 25 metalevel actions, computation-cost range 1e-4 to 1e-1, 10 x 1,000 training episodes, five shortlisted weight vectors and 5,000 additional evaluation episodes, and 2,000 test episodes per cost/arm condition. The prose does not unambiguously state whether the 5,000 additional episodes are per shortlisted vector or pooled across the five; both interpretations remain preserved. Exact discrete cost vector and author BO implementation settings remain unavailable from the inspected source.
- Sezener–Dayan bandit-tree experiment: depth 7 / 128 arms, requested-transition probability .75, correlated and uncorrelated reward cases, budget maxima 128 and 500, respectively, with 10,000 and 5,000 random reward-world seeds in the plotted experiments; paper comparator set includes UCT, VOI-based, Thompson, Bayes UCT and VOC(phi_n). Dynamic VOC(psi_n) was not used in the stochastic-transition bandit-tree panel due computational expense.
- BAMCP: source paper's Double-loop, Grid5, Grid10 and Dearden maze domains; root sampling, lazy sampling and rollout learning; UCT exploration c=3, epsilon-greedy rollout epsilon=.5, and 10–10,000 simulation range. The paper reports planning-time caps of 0.25/1.0/1.0/1.5 seconds per step and best mean returns 387.6/72.9/32.7/965.2 (with reported intervals 1.5/3/3/73). The current AETHER Beta-Bernoulli Arena is not represented as a paper-domain reproduction.
- KG: independent Normal arm means with common known Normal observation-noise variance and fixed measurement budget in the 2008 source paper, distinct from the correlated-normal 2009 paper and from the existing Beta-Bernoulli one-step specialization.

## v7.60 — Independent-normal KG policy specialization

Added `src/aether_v6/gaussian_kg_policy_v760.py`:
- Independent Normal posterior with common known observation-noise variance.
- Exact conjugate single-arm update.
- Action selection using the existing independent-normal KG closed-form index.
- Deterministic, seed-addressed fixed-budget episode runner.
- Terminal opportunity cost as the primary terminal-selection endpoint; cumulative sampling regret is secondary and not substituted for the terminal utility.
- Separate policy choices for KG, posterior-mean greedy, Thompson sampling and equal allocation.

This is not conflated with Beta-Bernoulli KG. The module explicitly states that it is not a reproduction of the complete 2008 paper's experiment suite or the 2009 correlated-normal policy.

## v7.61 — Bounded KG development diagnostic

Added `experiments/gaussian_kg_policy_development_v761.py` and `results/dev/gaussian_kg_policy_development_v761.json`.
- 256 development worlds for each of 2-arm and 5-arm conditions.
- Fixed horizon 20, prior mean 0, prior variance 1, observation-noise variance 1.
- KG, posterior-mean greedy, Thompson and equal allocation.
- Paired world/observation streams keyed by development seed.
- Mean/median terminal opportunity cost and bootstrap intervals; paired KG-minus-comparator differences.
- Explicitly marked development-only, not paper replication, not confirmatory.

Observed means (lower terminal opportunity cost is better):

| Arms | KG | Posterior-mean greedy | Thompson | Equal allocation |
|---:|---:|---:|---:|---:|
| 2 | 0.02754 | 0.06478 | 0.01834 | 0.02754 |
| 5 | 0.07639 | 0.21573 | 0.09823 | 0.10158 |

The 2-arm KG and equal-allocation results coincide in this symmetric-prior setup, consistent with the source theorem that for two alternatives KG samples the alternative with the largest posterior variance. The paired KG-vs-Thompson interval includes zero for both arm counts; this diagnostic does not establish superiority. The result is a small source-aligned software/policy check, not a paper-scale reproduction.

## v7.62 — Paper-protocol extraction and boundary checks

The source registry records known task dimensions and paper-reported execution settings while preserving unresolved details. It prevents the following scope inflation:
- BMPS AETHER BO hyperparameters are not represented as author settings.
- AETHER Arena BAMCP tests are not represented as Double-loop/Grid/Maze reproduction.
- The AETHER bandit-tree covariance-coordinate operationalization is not represented as exact author-code identity until the paper appendix/author implementation details are independently confirmed.
- AETHER's Dynamic VOC restricted quadrature is not represented as a canonical stochastic-bandit-tree paper baseline.

## v7.63 — G0–G6 exit criteria and dependency order

Added `docs/AETHER_G0_G6_Exit_Criteria_and_Execution_Order_v763.md`. It clarifies that G0–G5 must pass before G6 freezes the preregistration and disjoint seed/world manifests. G6 is passed before confirmatory execution; it is not a result-success gate. Confirmatory execution and independent reproduction follow G6, then the final evidence/release freeze and paper work.

G0 requires a qualified independent human review; G4 requires independent comparator sign-off. These cannot be closed by internal engineering. The absence of a reviewer does not prevent development-only comparator reproduction, but it does keep G0 and the independent-review component of G4 open.

## Validation

- Focused v7.59–v7.61 test group: 44 passed.
- Broader comparator-reproduction regression set (BMPS, IDS/V-IDS, KG, VOC/PST/UCT, BAMCP and new registry/policy tests): **129 passed** in 26.59 seconds.
- Full package collection: 802 tests, zero collection errors; the full suite was not run to completion in this increment.
- Python compilation passed; AST/JSON validation is recorded in `diagnostics/CANONICAL_REPRODUCTION_AUDIT_v763.json`.
- The bounded KG diagnostic completed for 2 x 256 development worlds x 4 policies.
- No confirmatory seed manifests or confirmatory results created.
- No gate promoted.
