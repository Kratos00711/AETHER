# Static/Dynamic VOC policy and stopping audit — v6.18

**Date:** 2026-12-02  
**Classification:** development-only source/policy audit  
**Gate:** G4 remains OPEN / NOT PASSED

## 1. Source-level finding: terminal decision rules differ

The v6.17 pilot selected the final root group using `static_root_values()` for every method. That is not method-faithful for Dynamic VOC. Sezener & Dayan define static values \(\phi_n\) and dynamic values \(\psi_n\) separately, and their Algorithm 1 returns the root action maximizing the value function used by the respective policy. Therefore:

- Static VOC's method-native terminal choice is \(\arg\max_a \phi_n(s_\rho,a)\), represented here by the maximum posterior mean among leaves in each root group.
- Dynamic VOC's method-native terminal choice is \(\arg\max_a \psi_n(s_\rho,a)\), represented in the restricted independent-Gaussian tree by the posterior expected maximum within each root group.
- UCT/random development comparators retain the static plug-in terminal estimator in this pilot.

The pilot now reports method-native decisions and realized simple regret as primary outputs. It separately records a common posterior-expected-maximum decision as a sensitivity diagnostic, so decision-rule differences remain visible rather than silently conflated.

Primary source: Sezener & Dayan (2020), Definitions 1–2 and Algorithm 1, especially the output rule in Algorithm 1. https://proceedings.mlr.press/v124/sezener20a.html

## 2. Deterministic counterexample

`experiments/voc_terminal_policy_audit_v6_18.py` creates a four-leaf, two-root-group posterior for which the static and dynamic terminal rules select different root actions.

| Root group | Static \(\phi\) | Dynamic \(\psi\) |
|---|---:|---:|
| 0 | 0.145829 | 0.457010 |
| 1 | 0.218685 | 0.354935 |

Static selects group 1; Dynamic selects group 0. This is a decision-rule counterexample, not a performance result. Raw values and inputs are saved in `results/dev/voc_terminal_policy_audit_v6_18.json`.

## 3. Stopping-rule correction

The paper states that the VOC-greedy policies stop if and only if every candidate computation has zero VOC (Section 4, Definition 3 discussion). Algorithm 1's finite-budget implementation stops when the maximum candidate VOC is negative or the budget is exhausted. Under exact population VOC values, these statements are consistent with nonnegative VOCs and a zero stopping boundary.

A finite Monte Carlo estimate can be negative because of estimator noise, including when the true VOC is positive. Therefore, stopping merely because a noisy Monte Carlo maximum is nonpositive is not a faithful test of the paper's all-zero condition.

The runner now distinguishes:

- `stop_rule="all_zero"`: requires the deterministic quadrature backend and stops only when every candidate VOC is within the explicit numerical zero tolerance. This is the supported paper-condition check in the restricted Gaussian tree.
- `stop_rule="nonpositive_mc"`: retains the old noisy threshold as a development heuristic only; it is not labelled paper-faithful.
- `stop_rule="fixed"`: uses the full fixed computation budget.

The legacy `stop_on_nonpositive=True` flag remains for compatibility but maps to `nonpositive_mc`. New work should use the explicit `stop_rule` argument.

The paper's exact stopping statement is visible in the primary PMLR PDF, Section 4 around Definition 3: https://proceedings.mlr.press/v124/sezener20a/sezener20a.pdf

## 4. Actual computation accounting

`GaussianBanditTree.run` now reports `computations_used`, `computation_budget`, `budget_exhausted`, `stop_rule`, `score_backend`, and the stop diagnostic. These fields make early stopping distinguishable from budget exhaustion. No computation is charged when the stopping condition is met before an observation is generated.

## 5. Validation

Targeted command:

```bash
PYTHONPATH=src python -m pytest -q tests/test_voc.py tests/test_voc_mc_untruncated_v65.py tests/test_voc_quadrature_reference_v617.py
```

Result: **21 passed in 11.30s**. `python -m compileall -q src tests` passed.

The complete suite collected 150 tests. The 300-second run timed out after 86 tests had reported progress (48% plus 14 additional tests); therefore, full-suite status is **NOT VERIFIED**. No aggregate pass is claimed.

## 6. Scope and limitations

This audit repairs policy-evaluation consistency and makes stopping semantics explicit for the already validated restricted Gaussian root-group model. It does not reproduce the full Sezener & Dayan MCTS search-graph implementation, correlated leaf posterior, stochastic transitions, rollout/UCT closure mechanics, canonical paper benchmark suite, or wall-clock/tuning parity. The deterministic quadrature reference has numerical error diagnostics, not formal interval-arithmetic certification.

**Gate decision: G4 remains OPEN / NOT PASSED.** No confirmatory seeds were generated.
