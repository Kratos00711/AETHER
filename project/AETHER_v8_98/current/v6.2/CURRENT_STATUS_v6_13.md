# AETHER v6.13 — current status

- Vectorized the independent dense-grid reference in `tests/test_ids_optimizer_v67.py`; retained its 2,001-point grid and test assertions.
- Reduced the VOC paired pilot unit test to a lightweight smoke test (2 seeds, 1 step, 32 outer samples); separate dynamic reproducibility and multi-root checks remain.
- Targeted results: IDS optimizer tests 13 passed (0.06s); VOC tests 6 passed (0.35s).
- Full package suite attempted repeatedly but exceeded the 300-second execution limit in aggregate. Full-suite status is **NOT VERIFIED**; do not inherit previous full-suite pass claims.
- No research algorithm, benchmark data, confirmatory seed, or scientific gate changed.
- G0 awaiting human review; G1 not passed; G2–G5 open/incomplete; G6 not frozen.
- Resume from this file, then `STATE.md` and `governance/GATE_LEDGER.md`.


## v6.14 — KG horizon applicability audit

- Clarified that `kg_values` is exact one-step KG for independent Beta-Bernoulli arms, not a finite-horizon multi-step optimal planner.
- Added independent exact two-step DP counterexample: for alpha=[1,1,2], beta=[2,3,3], one-step KG selects arm 0 while exact two-step DP selects arm 1. This is expected myopic-policy behavior, not a defect in canonical KG.
- Added validation for empty, malformed, non-finite, zero and negative posterior parameters.
- Targeted KG tests: 11 passed; compileall passed.
- G4 remains OPEN; no confirmatory seeds or experiments generated.
