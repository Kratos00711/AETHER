# AETHER v6.47 — Oracle-grounded action-quality audit

**Status:** completed secondary reanalysis of verified v6.44 development checkpoints. No new UCT runs or seeds.

## What changed
- Verified all 1,152 v6.44 checkpoint hashes and reconstructed 36,864 candidate records, 36,864 policy maps, and 9,216 run-level records.
- Recomputed exact oracle continuation actions from each latent world's arm means by dynamic programming.
- Added visited-state oracle action mismatch and occupancy-weighted mismatch measures.
- Added an exact performance-difference/Bellman-gap decomposition of policy regret.
- Maximum absolute difference between the Bellman-gap sum and stored exact policy regret: 8.326672684688674e-16.
- Within-world, effort-adjusted disagreement→oracle-mismatch coefficients positive in all 12 development cells; all exploratory 2,000-draw world-cluster percentile intervals excluded zero.
- Oracle-mismatch→regret coefficients also positive in all 12 cells; all exploratory intervals excluded zero.

## Interpretation
The evidence supports peer disagreement as a candidate diagnostic for oracle action errors in this finite benchmark. It does not establish causality, intervention benefit, generalization, algorithm superiority, or baseline fidelity. The oracle uses latent arm means and is privileged. Disagreement and mismatch both use the same policy maps; shared policy geometry remains a limitation. This is a reanalysis of v6.44, not independent replication. Intervals are exploratory and unadjusted across 12 conditions.

## Validation
- New v6.47 tests: 4 passed.
- Combined targeted v6.41/v6.44/v6.45/v6.46/v6.47 tests: 16 passed.
- `compileall` over `src`, `tests`, `experiments`: passed.
- Full integrated suite: **NOT VERIFIED**.

## Gate status
No gate promoted. G0 external review outstanding; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 not frozen. No confirmatory seed manifest generated.

## Next
External statistical review, then preregistered fresh-seed confirmatory protocol. If a causal claim is desired, design an intervention that changes disagreement/search allocation independently of evaluation labels.
