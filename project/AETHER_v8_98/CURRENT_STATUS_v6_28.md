# AETHER v6.28 — current continuation state

**Active development line:** v6.28 (v6 lineage retained)  
**Active package path:** `current/v6.2/` (repository continuity)  
**Classification:** development only; not preregistered or confirmatory.

## Completed

- Added `src/aether_v6/rollout_decomposition.py` with exact first-successor value/transition variance and Monte Carlo oracle-policy controls with and without terminal observation noise.
- Added `experiments/uct_rollout_error_decomposition_v628.py`: depths 3/4, both reward models, four independent latent environments per condition, every PST-height-1 frontier state-action, 4,096 samples/control.
- Added `tests/test_rollout_decomposition_v628.py`.
- Raw results: `current/v6.2/results/dev/uct_rollout_error_decomposition_v6_28.json`.
- Analysis: `current/v6.2/docs/UCT_Rollout_Error_Decomposition_v6_28.md`.

## Main development finding

Mean absolute adaptive-UCT bias vs exact Q*: depth 3 correlated 0.00649; depth 3 uncorrelated 0.00315; depth 4 correlated 0.04731; depth 4 uncorrelated 0.00850. Oracle-policy Monte Carlo gaps were 0.00580, 0.00026, 0.01112, 0.00029 respectively. The oracle uses evaluation-world latent means and is privileged diagnostic only, not a fair baseline. Results motivate a disjoint-training frozen-policy control; they do not yet isolate UCT adaptation from rollout-policy randomness.

## Validation

- Targeted suite: **13 passed**.
- Compileall: run before packaging (recorded in execution log).
- Full integrated suite: **NOT VERIFIED**.
- No confirmatory seeds, gate promotion, or posterior calibration claim.

## Gate status

G0 awaits independent review; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 NOT FROZEN. No confirmatory seed manifest generated.

## Next

Train a frozen continuation policy on independent training environments and evaluate it on disjoint held-out environments; compare against adaptive persistent UCT, privileged oracle and exact Q*. Match transition/reward sampling budgets, report policy gap and variance separately, and only then revisit Gaussian likelihood calibration.

Historical P0–P11, Track A, Track B v4/v5 and v6.26/v6.27 outputs remain preserved.
