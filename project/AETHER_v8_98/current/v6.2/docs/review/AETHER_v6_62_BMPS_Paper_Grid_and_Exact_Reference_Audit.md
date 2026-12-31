# AETHER v6.62 — BMPS paper-grid, exact-reference and protocol audit

**Date:** 2026-12-03  
**Classification:** source-level audit, input-validation repair and non-executing workload preflight  
**Gate:** G4 remains OPEN / NOT PASSED

## 1. Source-verified BMPS task contract

Callaway et al. (2018), *Learning to Select Computations*, Section 4.2.1–4.2.2 specify:

- independent Beta beliefs with initial `alpha_i = beta_i = 1`;
- one computation per arm, with posterior-predictive Bernoulli success/failure updates;
- computation reward `-lambda` and terminal reward `max_i alpha_i/(alpha_i+beta_i)`;
- arm counts `k in {2,3,4,5}`;
- total metalevel horizon `h=25`, with the final action forced to STOP (at most 24 computations);
- computation costs ranging from `1e-4` to `1e-1`;
- BMPS training with 10 iterations of 1,000 episodes each;
- five top weight vectors evaluated over 5,000 additional episodes, with the best selected;
- 2,000 independent test episodes for each arm-count × cost condition;
- reported comparisons against optimal metalevel DP, meta-greedy, blinkered, full deliberation and DQN.

The paper's Section 4.2 prose reports the cost **range**, not an exact enumerable cost vector. The seven-point log-spaced vector in the machine-readable preflight is therefore explicitly a proposed design grid, not a claim about the authors' exact values. Resolve this with the paper's supplementary materials/authors or an independent reviewer before freezing any reproduction grid.

Primary source: https://cocosci.princeton.edu/papers/callawayLearningToSelect.pdf (Sections 3, 4.2.1–4.2.3). UAI proceedings copy: https://auai.org/uai2018/proceedings/papers/269.pdf.

## 2. Existing implementation coverage

### Implemented and locally tested

- Independent Beta-Bernoulli belief updates and terminal posterior-mean decision.
- Multi-option `VOI_1`, global `VPI`, and single-arm relevance `VPI_sub` features.
- Feature-linear BMPS score with the simplex constraint on the first three weights and `w4 in [1,h]`.
- GP expected-improvement weight search (a transparent implementation choice; not established as source-code-equivalent to the authors' optimizer).
- Exact backward-induction metalevel DP and a blinkered reference for the independent-arm task.
- Meta-greedy and full-deliberation policy paths.
- A staged train/shortlist-selection/test runner with separate random streams and paper-reported nominal episode budgets.

### Material gaps

1. **DQN is absent.** The paper's Section 4.2 comparator set includes a DQN trained for 5,000,000 steps. No DQN implementation exists in the active `src`, `experiments`, or `tests` trees. A BMPS-vs-four-baseline comparison is not the complete published comparator set.
2. **No paper-scale run exists.** The checked-in protocol result is a tiny orchestration smoke test. Historical pilot JSONs are development-only and are not a full-grid replication.
3. **Exact cost levels remain unresolved.** Only the paper-reported range is currently source-verified in the paper prose.
4. **Optimizer parity is unresolved.** Current GP/EI proposal settings are transparent but not shown equivalent to the authors' exact implementation.
5. **Feature Monte Carlo budget is not source-reported.** The protocol default of 3,000 posterior draws per feature call is an implementation choice requiring sensitivity and resource accounting.
6. **Exact-DP scale is a concern.** With at most 24 Bernoulli observations, the number of possible success/failure count vectors up to that depth is bounded by `C(24+2k,2k)`: 20,475 (k=2), 593,775 (k=3), 10,518,300 (k=4), and 131,128,140 (k=5). These are state-space upper bounds, not measured cache counts. The Python `lru_cache` implementation has not been shown feasible at k=5, h=25.
7. **No matched resource audit exists.** The same episode count is not the same computation count or wall-clock budget. Feature Monte Carlo, BO fitting, DP, DQN training, environment simulation, scoring and logging must be accounted for separately.
8. **No independent source-code reproduction or reviewer sign-off exists.**

## 3. Prospective workload preflight — not executed

The preflight uses a seven-point geometric cost proposal spanning the source-reported endpoints. It is deliberately labelled `USER_OR_REVIEWER_SPECIFIED_NOT_ASSERTED_AS_PAPER_EXACT`.

For the proposed 4 arm counts × 7 cost values = 28 conditions:

- nominal episodes per condition: `10*1000 + 5*5000 + 2000 = 37,000`;
- nominal total episodes: `1,036,000`;
- maximum computation actions per episode: 24;
- at 3,000 posterior draws per feature call, an upper bound is 2.664 billion posterior-draw rows per condition;
- summed over the proposed grid, the conservative scalar Beta-variate upper bound is 261.072 billion (actual counts depend on early stopping and arm count).

These figures are workload estimates only. **No episodes, BO runs, seeds, DP sweeps, DQN training, or benchmark experiments were launched.**

The exact-DP state upper bounds above make it unsafe to promise that full DP can be evaluated for every k/h cell using the current in-memory cache. A memory/runtime feasibility study on authorized development resources is required before committing to that reference grid.

## 4. v6.62 implementation repairs

- Added fail-closed finite/positive Beta-shape validation to BMPS feature paths.
- Added finite simplex and cost-weight validation to the multi-option BMPS policy score and episode entry point. NaN weights can no longer pass the simplex comparisons and reach `argmax`.
- Exact DP, exact first-action DP and blinkered reference now reject fractional/invalid Beta counts, negative/non-finite costs and invalid remaining horizons rather than silently truncating counts with `int()`.
- The paper-protocol runner now rejects duplicate episode seeds **within** each train, selection or test partition as well as collisions between partitions.
- Added a non-executing grid-preflight helper. It computes nominal episode counts, feature-draw upper bounds, exact-DP state upper bounds and missing comparator coverage; it does not create seeds or execute experiments.

## 5. Validation

Targeted BMPS regression batch (v6.62 validation, multi-option features, exact DP, horizon semantics, staged protocol and untruncated MC): **34 passed**. One expected scikit-learn GP kernel convergence warning occurred in the deliberately reduced protocol smoke test. Python compilation is checked separately in the v6.62 status. Full integrated workspace suite remains **NOT RUN / NOT VERIFIED**.

The validation tests include no full-grid BMPS training or performance comparison. The only protocol tests use a monkeypatched episode evaluator or tiny existing unit fixtures.

## 6. Gate disposition and next dependencies

**G4 remains OPEN / NOT PASSED.** This increment does not establish paper-scale BMPS replication, complete baseline fidelity, matched resource budgets or AETHER superiority.

Before any full paper-scale BMPS run:

1. resolve the exact cost vector and optimizer settings with source-level evidence or explicit reviewer-approved deviations;
2. implement or formally scope out the paper's DQN comparator;
3. establish exact-DP feasibility (or a validated equivalent reference) for each declared k/h cell;
4. predeclare the feature-MC budget and quantify decision-ranking error;
5. define matched simulation-count and end-to-end wall-clock accounting;
6. obtain independent reviewer approval and comply with the global gate/seed freeze.

G0 OPEN; G1 NOT PASSED; G2 OPEN / INCOMPLETE; G3 OPEN / NOT DEMONSTRATED; G4 OPEN / NOT PASSED; G5 OPEN / INCOMPLETE; G6 NOT FROZEN. No gate promotion.
