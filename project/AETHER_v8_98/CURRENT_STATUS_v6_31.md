# AETHER v6.31 — current continuation state

**Active development line:** v6.31 (v6 lineage retained)  
**Active package path:** `current/v6.2/` (repository continuity)  
**Classification:** development diagnostic; not preregistered or confirmatory.

## Completed

- Added `src/aether_v6/budgeted_frozen_policy.py` with exact-budget frozen-policy training using balanced-random or policy-disagreement arm allocation, plus exact policy-value evaluation.
- Added `tests/test_budgeted_frozen_policy_v631.py`.
- Added `experiments/budget_matched_policy_uct_v631.py` and raw result `results/dev/budget_matched_policy_uct_v6_31.json`.
- Added `docs/Budget_Matched_Frozen_Policy_UCT_Audit_v6_31.md`.
- Every candidate state-action receives B noisy terminal reward observations for frozen-policy training or B persistent UCT simulations; policies are evaluated on disjoint streams.

## Main finding

Policy-disagreement allocation often improves on balanced-random allocation in correlated Gaussian conditions. At depth 4 and B=64, mean policy regret was 0.00585 for policy-disagreement vs 0.00890 for balanced random. UCT-extracted policy regret was 0.06557 in that same condition. However, UCT also pays tree-management computation and its extraction uses LEFT for unvisited states; this is not a wall-clock-matched superiority comparison.

The UCT-extracted policy showed substantially higher regret in correlated Gaussian conditions, but the diagnostic has only eight worlds per condition and exploration coefficient 0.5. No general conclusion about UCT is warranted.

## Validation

- New v6.31 tests: 5 passed.
- Targeted combined regression suite: **59 passed in 12.54s**.
- `python -m compileall -q src tests`: passed.
- Full integrated suite: NOT VERIFIED.
- No confirmatory seed manifest, gate promotion, or posterior calibration claim.

## Gate status

G0 awaits independent review; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 NOT FROZEN. No confirmatory seeds generated.

## Next

Improve UCT policy extraction/fallback reporting, add explicit wall-clock and operation accounting, and repeat on more independent environments and exploration coefficients selected on a separate tuning split. Preserve v6.29/v6.30 evidence unchanged.

Historical P0–P11, Track A, Track B v4/v5 and earlier v6 outputs remain preserved.
