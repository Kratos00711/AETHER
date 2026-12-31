# Track B G1 v5 audit correction — 2026-11-30

## Correction to the live execution log
The earlier chat statement that the Arena-Deep v2 implementation had reversed success/failure pseudo-count indices was incorrect. Direct source inspection of `src/triage_b/arena_deep_stateful.py` shows that `Counts` is ordered `(successes, failures)` and `transition()` increments index 0 for `success == 1` and index 1 for `success == 0`. `posterior_mean()` adds these to Beta alpha and beta respectively. The implementation is internally consistent.

The two explicit regression tests `test_success_observation_updates_success_pseudocount_and_raises_mean` and `test_failure_observation_updates_failure_pseudocount_and_lowers_mean` verify this mapping. Do not claim an environment indexing bug or claim v5 fixed one.

## What v5 actually is
`run_g1_stateful_v5.py` is a fresh development rerun with a new output/checkpoint name and changed tuning candidate set (`M={16,32}` rather than `{32,64}`). The testbed transition code is unchanged from v4. The `bugfix` field and bug-fix wording in the v5 result metadata are inaccurate and must be disregarded. V4 is not invalidated by an indexing bug. v5's result is separately classified development-only because its tuning and held-out roots are development roots, not a preregistered confirmatory seed family.

## Correct v5 development result
G1 v5 did not pass the necessity gate:
- vs B1: mean improvement 0.2933507; paired root-cluster 95% CI [0.2655061, 0.3195524]; one-sided sign-flip p=0.0001.
- vs tuned depth-1 expectimax: mean improvement -0.0068078; paired root-cluster 95% CI [-0.0236401, 0.0095628]; one-sided sign-flip p=0.7853.
- The gate requires at least 0.02 improvement and a positive CI/sign-flip result against BOTH B1 and tuned expectimax. The expectimax comparison fails; therefore `G1_pass=false`.

Interpretation: the posterior-sampled stateful planner beats the deliberately myopic B1 baseline but does not demonstrate necessity over the tuned expectimax comparator in this development testbed. This is not confirmatory evidence and does not settle the broader research question.

## G2 calibration correction
The corrected G2 v2 calibration reports DP-vs-order-64 quadrature absolute differences:
- g2-low: 1.11e-15
- g2-mid: 8.88e-16
Order-32 vs order-64 maximum differences are 2.15e-4 and 1.20e-4 respectively. The numerical regret decomposition closure is at floating-point precision. These are development calibrations; quadrature order 64 is a numerical reference, not a formal analytic certificate.

## Required next work
1. Remove the inaccurate `bugfix` claim from `results/trackB/dev/g1_stateful_v5.json` and runner metadata; replace it with a provenance note that v5 changes tuning candidates only.
2. Preserve v4 and v5 outputs as separate development runs.
3. Add a full regression run record.
4. Redesign G1 only if the scientific rationale is explicit and preregistered before using a fresh seed family. Do not tune the stateful environment to manufacture a pass.
