# AETHER v6.65 — Current Status

**Increment:** BMPS formula-fidelity and numerical-reference audit.  
**Date:** 3 December 2026.  
**Base:** complete v6.64 integrated workspace.

## Deliverables
- `tests/test_bmps_fidelity_v665.py`: independent quadrature checks for two-arm global VPI and per-arm VPI-sub; Monte Carlo-SE comparisons; three-arm one-hot relevance, simplex-boundary, and reproducibility tests.
- `docs/review/AETHER_v6_65_BMPS_Canonical_Formula_Fidelity_Audit.md`: source-to-code audit, numerical validation, unresolved author settings, and explicit non-claims.
- `docs/review/AETHER_v6_65_BMPS_Canonical_Formula_Fidelity_Contract.json`: machine-readable source requirements and implementation-choice separation.
- Updated `docs/review/AETHER_v6_60_Baseline_Fidelity_Contract.json`, `Master_Plan_v6.md`, and `governance/GATE_LEDGER.md`.

## Findings
- Active multi-option Beta-Bernoulli BMPS is structurally formula-aligned with paper VOI1, global VPI, one-hot computation-specific VPI-sub, constrained linear VOC, simplex/cost-weight bounds, direct policy-search objective, and positive-score/STOP rule.
- This does not establish exact author-code reproduction or general-domain canonical fidelity.
- GP kernel, EI acquisition settings, candidate pool, initial BO design, and posterior MC sample count are implementation choices not specified in the inspected main text.
- The exact discrete cost vector remains unresolved. The 5,000 selection-episode wording remains ambiguous as to per-candidate versus pooled-total interpretation.

## Validation
- Focused BMPS regression suite: **40 passed**, one existing scikit-learn GP noise-level convergence warning.
- Independent deterministic quadrature and Monte Carlo-SE tests passed.
- Full integrated suite: NOT RUN / NOT VERIFIED.
- Python compilation and JSON validation: to be recorded in the final package integrity report.

## Not performed
No paper-scale BMPS BO/selection/test grid, 5M-step DQN training, h=25 exact-DP sweep, matched-resource benchmark, confirmatory seed generation, or confirmatory experiment. No gate promotion.

## Gate state — unchanged
G0 OPEN; G1 NOT PASSED; G2 OPEN / INCOMPLETE; G3 OPEN / NOT DEMONSTRATED; G4 OPEN / NOT PASSED; G5 OPEN / INCOMPLETE; G6 NOT FROZEN.
