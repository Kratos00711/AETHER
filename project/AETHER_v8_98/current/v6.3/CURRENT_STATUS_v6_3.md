# AETHER current status — v6.3 development continuation

**Date:** 1 December 2026  
**Active line:** v6 (current working snapshot v6.3)  
**Evidence class:** development only; no confirmatory protocol frozen and no confirmatory seeds generated.

## v6.3 change from v6.2

- Hardened `decompose()` against non-finite perfect-information, Bayes-adaptive and approximate-policy values. NaN previously bypassed the negative-component checks because comparisons with NaN are false.
- Hardened `bounded_reference_error()` against NaN/infinite/negative error bounds.
- Added regression tests for those cases.
- Preserved v6.2 byte-for-byte as the parent snapshot in `../v6.2/`.

## Validation

- `PYTHONPATH=src python -m pytest -q`: **58 passed**.
- `python -m compileall -q src tests`: passed.
- This validates software behavior only; it does not pass any scientific gate.

## Gate status inherited from v6.2

| Gate | Status |
|---|---|
| G0 | Awaiting independent expert review |
| G1 | Not passed |
| G2 | Incomplete |
| G3 | Not demonstrated |
| G4 | Incomplete |
| G5 | Incomplete |
| G6 | Not frozen |

## Immediate technical priorities

1. Continue BAMCP exact-DP calibration across horizons, posterior states and simulation budgets; audit backup semantics and convergence.
2. Complete independent-world EVPI/R_comp/total-regret estimator calibration, including bias, RMSE, interval coverage and Monte Carlo uncertainty.
3. Validate Static/Dynamic VOC against published deterministic toy calculations; quantify nested-MC error.
4. Complete canonical BMPS/IDS/V-IDS/KG fidelity and equal tuning budgets.
5. Demonstrate learned allocator headroom/fairness against equal split, fixed-prior and random feasible baselines.
6. Measure end-to-end deadline performance on pinned hardware, including startup, inference, routing, logging and fallback.
7. Only after G0–G5 pass, freeze preregistration and generate disjoint confirmatory seeds.
