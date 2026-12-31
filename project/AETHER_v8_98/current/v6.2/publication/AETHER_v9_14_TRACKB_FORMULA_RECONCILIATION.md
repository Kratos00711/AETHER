# v9.14 Track B formula reconciliation against current v6.2

**Classification:** source-level reconciliation with development-only synthetic formula tests. It is not independent review, a benchmark comparison, a reproduction of v9.14 results, or authorization to use F914.

**Active branch:** `current/v6.2`. The supplied v9.14 files remain in the candidate-evidence directory. Frozen Track B v4 sources were read only. No seed was allocated; no simulation or result-generation script was executed.

## Files reviewed

The candidate formulas are in the preserved v9.14 `analytic_trackb.py`; its `run_s1_s2.py` and `V9_14_PROTOCOL.md` were inspected as text only. The current branch's corrected implementation is `publication/v9_13_independent_scientific_audit/run_independent_replication.py`. Frozen Track B v4 reference functions are `historical/TrackB_release_v4/frozen_source/AETHER_TrackB_Redesign_v4/src/aether_v4/model.py` and `allocator.py`. SHA-256 values for all six reviewed sources and the regression test are recorded in `AETHER_v9_14_TRACKB_FORMULA_RECONCILIATION.json`.

## Reconciled mappings

| v9.14 quantity or method | current/frozen v4 implementation | finding |
|---|---|---|
| Two-bit parity accuracy `0.5 + 0.5(2q−1)^2`; posterior-weighted terminal accuracy | `model.incremental_terminal_value(p,d=2)` and `terminal_accuracy` | Algebraically identical at `d=2`; v9.14 exposes `q_high`, `q_low`, sensitivity and prior as parameters, while frozen v4 fixes them at 0.99, 0.51, 0.95 and 0.5. |
| Dynamic allocation score: stake × a mixture of prior and screen-posterior expected terminal gain | `allocator.dynamic_completed`, default `signal_weight=0.5` | Same default score, three slots, and stable low-project-ID tie break. The v9.14 grid's weights and task parameters extend beyond the frozen confirmatory configuration; those grid points are sensitivity analyses, not frozen v4 results. |
| Pair-aware fixed-prior baseline | `allocator.fixed_prior_completed` | Same default ranking by stake × prior expected gain, with no screen input to the score. Three slots complete the three highest-scoring projects. |
| Equal split `[2,2,1,1]` | `allocator.equal_split_completed(n=4,total_budget=10)` | Same completed pair `{0,1}` under the default four-project, 10-query budget. v9.14's helper hardcodes `(0,1)`, so it should not be treated as a general equal-split implementation for arbitrary project counts or budgets. |
| Oracle allocation and normalized terminal return | `allocator.oracle_completed` and `normalized_return` | Same default upper-bound selection and reward semantics; the oracle uses latent quality and is diagnostic only. Floating summation differs at machine precision in some states; synthetic checks use absolute tolerance `1e-15`. |
| Adaptive continue/stop after the screen | `model.adaptive_stopping_policy` | The strict decision `full − 3c > 0.5 − c` is equivalent to incremental value `> 2c`; verified for both screen outcomes across costs 0, .01, .03, .05, .10 and .15. |

## Estimand and evidence differences that remain

- v9.14's S1/S2 exact formulas and grids do not create an independent replication: its protocol states that it was written after corrected Track B results were known and is not blind or independent.
- The v9.14 S1 simulation cross-check names F914 (4,096 roots). Its source report says that family was consumed. The current literal scan did not find a complete F914 manifest. Ownership and derived-stream lineage are unresolved; do not regenerate or reuse this family.
- v9.14 S2 evaluates adaptive stopping against the *best fixed query budget* across 0–3 queries. Frozen v4 H2's registered primary comparison is adaptive stopping against the fixed three-query policy; H2 stores fixed-budget candidates descriptively, but those do not replace its registered comparator. These estimands must not be merged.
- The v9.14 generalized allocation regimes, exact enumeration and F914 Monte Carlo cross-check do not demonstrate superiority over BMPS, dynamic VOC, or external domains. No outcome comparison was performed here.
- Candidate `allocation_choice_sets` accepts a configurable `slots` count but its equal-split branch remains `(0,1)`. Its current S2 grid varies stakes, signal weight and task parameters while retaining the default four-project/three-slot setup; broader uses need a corrected equal-split helper and tests before claims.

## Development-only validation

Added `tests/test_v914_trackb_formula_reconciliation.py`. It imports only the candidate analytic helper and frozen formula helpers. It exhaustively checks 16 public screen patterns × 16 latent-quality patterns under the default task, and checks the 12 screen/cost stopping decisions listed above. Result: **2 passed**. The one failed assertion encountered during test development was solely a 1e-16 floating summation-order difference; the final test uses a declared absolute tolerance of `1e-15`. No v9.14 release runner, Monte Carlo cross-check, historical result generator, or confirmatory seed was invoked.

## Gate status and required action

This strengthens internal source-semantic evidence for the v9.14 Track B parity-chain formulas. It does not close P4, P6, P7, P8, P9, P10 or P11 and does not promote any gate. P4 remains open pending an independent methods reviewer validating the baseline semantics against the registered estimand. P7 remains open pending seed-family ownership/lineage reconciliation and independent disjointness review. Stage 2 remains open and unfrozen; Stage 3 and new confirmatory execution remain unauthorized.
