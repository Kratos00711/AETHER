# AETHER v9.14 Protocol: pair-aware allocation baseline, regime map, exact values (S1, S2, S3, S8)

**Status and honesty statement.** This protocol was written *after* the Track B v4 corrected replication results were known, by the same assistant tooling that analysed them. It is therefore not blind and not independent. The primary analyses are **exact enumerations** (no sampling randomness). A simulation cross-check uses a fresh seed family. Nothing here authorises confirmatory claims about any method outside the stated testbed.

## 1. Testbed and estimands
Track B v4 parity-chain testbed as implemented in `analytic_trackb.py` (mirrors `publication/v9_13_independent_scientific_audit/run_independent_replication.py`). Default parameters: q_high 0.99, q_low 0.51, screen sensitivity = specificity 0.95, query cost 0.03, stakes (1.0, 1.1, 0.9, 1.2), 3 completion slots, prior 0.5, dynamic signal weight 0.5.

Allocation methods (expected normalised return, exact): `dynamic`, `equal_split` ([2,2,1,1]; completes projects 0 and 1), `pair_aware_fixed` (completes the 3 highest stake x prior-value projects; no screen information), `oracle` (knows latent regimes).
**Primary allocation comparison: dynamic minus pair_aware_fixed.** Secondary: dynamic minus equal_split; pair_aware_fixed minus equal_split.

## 2. Predictions (stated before the S1/S2 run)
- P1: pair_aware_fixed > equal_split at default parameters.
- P2: dynamic >= pair_aware_fixed at every grid point.
- P3: dynamic minus pair_aware_fixed is zero at sensitivity 0.5 and non-decreasing in sensitivity.
- P4: full-horizon advantage R_comp = V_BA - 0.5 equals the closed form and increases with q_high and with q_low.
- P5: adaptive-stopping advantage over the best fixed budget is 0 at cost 0, positive near the default cost, and negative at cost 0.15 (the screen always costs one query).

## 3. Regime map (exact)
Sensitivity {0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 0.99}; (q_high, q_low) in {0.8, 0.9, 0.99} x {0.51, 0.6, 0.7}; cost {0, 0.01, 0.03, 0.05, 0.1, 0.15}; stakes {default, equal (1,1,1,1), dispersed (0.5,1,1.5,2)}; signal weight {0.5, 1.0}.

## 4. Simulation cross-check
Seed family F914 = integers 914000001..914004096 (4,096 roots), consumed once, by the corrected-replication allocation code path. Acceptance: for each of the four methods, |Monte Carlo mean - exact| <= 4 standard errors. Disjointness: no number 9140xxxxx in the range appears in any text, JSON, Python, Markdown or CSV file of the workspace (checked before the run; evidence in `results/seed_disjointness_v914.txt`).

## 5. Reporting rules
Every grid point and every prediction outcome is reported, passing or not. A difference is called *material* if >= 0.02 normalised return (descriptive only; no p-values for exact quantities). No parameter, grid or prediction may be changed after the run; changes require a new protocol version.

## 6. Out of scope
Faithful dynamic VOC and BMPS comparators (S4), external testbed execution (S5), timing on a second machine (S7), human sign-offs (H1-H10).
