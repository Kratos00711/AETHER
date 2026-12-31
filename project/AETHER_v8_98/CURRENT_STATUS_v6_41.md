# AETHER v6.41 — current development status

**Active line:** v6 remains active. Historical P0–P11, Track A, Track B frozen releases, and earlier v6 evidence remain preserved.

## Increment

v6.41 performs a run-level, within-world analysis of UCT policy regret against leave-one-run-out disagreement on commonly visited states. It reuses the exact v6.40 deterministic replay; it does not run new UCT searches or constitute an independent replication.

- 48 independent worlds per condition × 8 search runs/world × 4 candidate leaves.
- Depths 3/4; correlated Gaussian and uncorrelated Uniform reward models.
- Frozen exploration grid: 0.5, sqrt(2), 2.0.
- 4,608 run-level records across 12 conditions.
- Run disagreement compares each run against the other seven runs, restricted to commonly visited states, then averages across four candidate leaves.
- World fixed effects subtract each world's mean regret and disagreement before estimating association.
- 5,000 world-cluster bootstrap draws per condition, retaining all eight run observations within each sampled world.

## Main result

All 12 fixed-effect Pearson associations are positive, ranging from 0.365 to 0.753. Their exploratory 95% world-cluster bootstrap intervals are all above zero. Fixed-effect Spearman associations are also positive (0.306–0.814). Mean within-world Kendall tau-b ranges from 0.247 to 0.723.

This indicates that the run-level association is not explained solely by additive between-world difficulty differences in this replay. It remains observational and non-causal. Disagreement is calculated from the same policy maps as regret; each run's score uses the other seven runs, so run-level records are dependent within world. The cluster bootstrap retains this dependence. Only eight runs/world and no multiplicity adjustment; do not make confirmatory claims.

## Validation

- v6.41 tests: 3 passed.
- Combined v6.40 visitation + v6.41 analysis tests: 6 passed in 0.74 seconds.
- Python `compileall` over `src`, `tests`, and `experiments`: passed.
- Full integrated test suite: NOT VERIFIED.

## Gate status

G0 independent mathematical review outstanding. G1 NOT PASSED. G2 OPEN. G3 OPEN. G4 OPEN / NOT PASSED. G5 OPEN. G6 not frozen. No confirmatory seed manifest; no Gaussian rollout likelihood calibration claim.

## Next

Plan an independent, preregistered replication with more worlds and search runs. Add predeclared computational-effort covariates (tree simulations, node expansions, coverage, runtime) to determine whether disagreement adds predictive information beyond search effort. Keep the exploration grid frozen; no post-hoc coefficient selection.
