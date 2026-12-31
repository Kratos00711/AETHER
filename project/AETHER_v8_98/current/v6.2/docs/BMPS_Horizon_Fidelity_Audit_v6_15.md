# BMPS horizon-fidelity audit — v6.15

**Date:** 2026-12-02  
**Classification:** development source audit / implementation repair  
**Gate:** G4 remains OPEN / NOT PASSED

## Canonical protocol checked

Callaway et al., *Learning to Select Computations* (UAI 2018), sections 4.1.1 and 4.2.1, define the horizon `h` as the maximum number of metalevel actions and require the final metalevel action to be STOP/predict. Therefore, at most `h-1` computation actions are permitted. The one-parameter task uses `h=30`; the multi-option Bernoulli task uses `h=25`.

Primary source: https://cocosci.princeton.edu/papers/callawayLearningToSelect.pdf (see pp. 4–5; PDF page numbering may differ from proceedings pagination).

## Finding: off-by-one computation budget

The prior episode evaluators used `while n < horizon`, permitting `h` computations followed by an implicit terminal prediction. The exact DP likewise recursed over `h` computation opportunities. This did not match the paper's definition of `h` total metalevel actions with a mandatory final STOP action.

## Repair

- `run_episode`: maximum computations is now `horizon - 1` for the one-parameter `h=30` task.
- `run_bmps_multi_episode`: maximum computations is now `horizon - 1` and its default horizon is 25.
- `run_meta_episode`: maximum computations is now `horizon - 1`; exact and blinkered baselines receive the remaining computation count, not total action count.
- `exact_meta_dp`: its `horizon` argument now means total metalevel actions; recursion depth is `horizon - 1`. It returns `total_horizon` and `max_computations` for auditability.
- `tune_bmps_multi_bo` default horizon changed from the development convenience value 12 to the paper task's 25. This does not reproduce the paper's BO training budget.
- Positive-integer horizon validation added to episode/DP entry points.

## Tests and observed execution

Targeted BMPS suite:

```text
PYTHONPATH=src pytest -q tests/test_bmps.py tests/test_bmps_multi.py tests/test_bmps_horizon_v615.py
16 passed in 1.07s
```

The new tests verify `h=1` forces immediate prediction, `h=2` permits at most one computation, and a full-deliberation comparator performs exactly `h-1` computations. The complete package test suite was attempted but exceeded the 300-second execution limit at approximately 52% progress. Full-suite status is **NOT VERIFIED**. `compileall` is recorded separately in the current status.

## Remaining BMPS reproduction gaps

This repair closes only a horizon semantics defect. It does **not** reproduce the complete Callaway et al. multi-option experiment. Still outstanding:

- paper-level BO training schedule and objective episode budgets (reported as 10 iterations of 1,000 episodes in the paper's multi-option experiment);
- paper's selection protocol using five top weight vectors and 5,000 additional episodes, followed by 2,000 independent test episodes per cost/arm-count condition;
- full `k=2..5`, `h=25`, and computation-cost grid `10^-4..10^-1`;
- exact-DP feasibility/reference checks over the full grid;
- matched tuning budgets and end-to-end compute/wall-clock accounting against all baselines;
- uncertainty intervals and paired statistical comparisons.

Do not cite the historical BMPS pilot scores as a paper replication. No confirmatory seeds are generated and G4 remains open.

## Gate decision

**G4 remains OPEN / NOT PASSED.** The previous evaluator could overrun the canonical computation budget by one. The horizon repair is covered by targeted regression tests; full-suite validation and paper-scale reproduction remain outstanding.
