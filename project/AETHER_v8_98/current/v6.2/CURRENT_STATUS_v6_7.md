# AETHER v6.7 — Current Status

**Updated:** 2026-12-01  
**Active development line:** v6.7  
**Historical sources:** P0–P11, Track A and Track B archives remain preserved and read-only.

## v6.7 work completed
- Replaced bounded scalar minimization of each IDS/V-IDS action pair with an analytic endpoint/stationary-point evaluation.
- Added strict validation for non-finite, negative and malformed regret/information vectors.
- Removed denominator flooring that previously concealed zero-information cases.
- Added explicit ratio semantics: 0/0 is treated as zero regret/no information; positive regret/zero information is infinite.
- Added independent dense-pair-grid regression tests and edge-case coverage.
- Randomized stress test: 2,500 vectors, k=2,3,4,5,8; maximum absolute objective discrepancy approximately 5.9e-11 against an independent analytic pair enumeration.
- Full software suite: **107 passed**; compilation passed.

## Scientific gates
- **G0:** independent human mathematical review outstanding.
- **G1:** not passed; BAMCP has not demonstrated reliable superiority to the strong shallow planner.
- **G2:** open; finite-world interval work is not yet sequential posterior-state calibration.
- **G3:** open; allocator headroom/fairness stress tests remain.
- **G4:** open; V-IDS conditional mean fixed, IDS/V-IDS mixture optimizer validated numerically, and one-step KG checked. Full canonical baseline replication and tuning parity remain incomplete.
- **G5:** open; integrated matched-budget/runtime/power comparison incomplete.
- **G6:** not frozen; no confirmatory seed manifest generated.

## Next
1. Expand IDS/V-IDS posterior feature validation across a broader prior/posterior grid.
2. Validate IDS and V-IDS action probabilities and regret on canonical independent Beta-Bernoulli tasks.
3. Audit whether one-step KG is an adequate comparator for the sequential task or whether a multi-step KG baseline is required.
4. Complete BMPS paper-scale k=2..5 protocol and Static/Dynamic VOC reference validation.
5. Complete allocator G3 stress tests and matched-budget G5 integration only after baseline fidelity is stable.

## Reproduction
Run `./run_tests.sh` from this package directory.
