# AETHER v6.47 — Oracle-grounded action-quality audit

**Classification:** secondary deterministic reanalysis of the verified v6.44 fresh-seed development experiment. No new UCT searches, worlds, or seeds were generated. This is not an independent replication or confirmatory study.

## Question

Does peer-relative UCT policy disagreement track errors against an exact oracle policy, and do oracle action errors account for decision regret in this finite tree benchmark?

This audit addresses the shared-policy-map concern from v6.46 with an explicit latent-environment oracle label. It does **not** make the oracle label statistically independent of the extracted policy: both disagreement and action mismatch are functions of the same policy maps. The oracle action labels, however, are derived independently from each world's latent arm means by exact dynamic programming, rather than from peer agreement or the regret values.

## Source and integrity

- Source experiment: v6.44, 96 independent worlds per depth × reward-model stratum.
- 8 UCT search replicates per world and frozen exploration coefficient.
- Frozen coefficients: 0.5, sqrt(2), 2.0.
- 1,152 atomic checkpoint units; all SHA-256 hashes verified.
- 36,864 candidate records and 36,864 policy-map records reconstructed.
- 9,216 run-level records rebuilt.
- No search was rerun; v6.44 source results were not modified.

## Oracle construction and action-quality measures

For every latent world, exact dynamic programming over its true terminal arm means computes the optimal continuation action at every internal state. For each candidate leaf and UCT run:

1. **Visited-state oracle action mismatch:** fraction of UCT-visited reachable continuation states where the extracted action differs from the exact oracle action.
2. **All-reachable mismatch:** reported separately as a fallback-inclusive sensitivity; it is not the primary mismatch measure.
3. **Occupancy-weighted mismatch mass:** expected number/mass of oracle-suboptimal state decisions encountered under the extracted policy; visited-only and all-state variants are retained.
4. **Bellman-gap regret decomposition:** at each continuation state, compute the exact local optimal-action gap and weight it by the probability that the extracted policy reaches that state. Summing these local gaps must equal exact frozen-policy regret.

The Bellman identity was checked across all candidate records. Maximum absolute difference between occupancy-weighted Bellman-gap sum and the stored exact policy regret was **8.33e-16** (floating-point roundoff).

## Run-level analysis

Each run's four candidate-leaf measures are averaged. The primary predictor is leave-one-run-out peer disagreement on common-visited states. Regressions demean outcomes and predictors within each latent world and adjust for tree-node count and sampling wall-clock time. Tree-simulation counts are fixed by design within each condition and are not estimated as a varying covariate. Each condition has 96 world clusters and 768 run records. Intervals use 2,000 nonparametric world-cluster bootstrap draws, retaining all eight dependent runs in each sampled world. Intervals are exploratory and unadjusted across the 12 condition cells.

### Results

`beta(disagreement -> oracle mismatch)` is the standardized within-world coefficient predicting visited-state oracle action mismatch. `beta(oracle mismatch -> regret)` is the standardized within-world coefficient predicting exact policy regret, controlling for tree-node count and sampling time.

| Depth | Reward model | c | Mean visited mismatch | beta: disagreement → mismatch [95% CI] | beta: mismatch → regret [95% CI] |
|---:|---|---:|---:|---:|---:|
| 3 | Correlated Gaussian | 0.5 | 0.212 | 0.09253 [0.08413, 0.10002] | 0.03141 [0.02701, 0.03645] |
| 3 | Correlated Gaussian | sqrt(2) | 0.171 | 0.09151 [0.08477, 0.09740] | 0.02433 [0.02143, 0.02779] |
| 3 | Correlated Gaussian | 2.0 | 0.160 | 0.09685 [0.09111, 0.10255] | 0.02350 [0.02075, 0.02677] |
| 3 | Uncorrelated Uniform | 0.5 | 0.404 | 0.06508 [0.05055, 0.07927] | 0.00238 [0.00214, 0.00262] |
| 3 | Uncorrelated Uniform | sqrt(2) | 0.397 | 0.06476 [0.04913, 0.08023] | 0.00239 [0.00215, 0.00264] |
| 3 | Uncorrelated Uniform | 2.0 | 0.399 | 0.06112 [0.04905, 0.07334] | 0.00227 [0.00203, 0.00250] |
| 4 | Correlated Gaussian | 0.5 | 0.233 | 0.05646 [0.05206, 0.06064] | 0.03399 [0.03023, 0.03825] |
| 4 | Correlated Gaussian | sqrt(2) | 0.193 | 0.05511 [0.05111, 0.05939] | 0.02573 [0.02338, 0.02812] |
| 4 | Correlated Gaussian | 2.0 | 0.180 | 0.04981 [0.04649, 0.05309] | 0.02287 [0.02062, 0.02521] |
| 4 | Uncorrelated Uniform | 0.5 | 0.416 | 0.03211 [0.02475, 0.03967] | 0.00247 [0.00224, 0.00271] |
| 4 | Uncorrelated Uniform | sqrt(2) | 0.407 | 0.03227 [0.02562, 0.03909] | 0.00234 [0.00213, 0.00254] |
| 4 | Uncorrelated Uniform | 2.0 | 0.413 | 0.03548 [0.02967, 0.04186] | 0.00248 [0.00225, 0.00272] |

All 12 exploratory intervals for each association exclude zero. This is not multiplicity-adjusted confirmatory inference. The coefficient magnitudes differ by reward model and depth; do not compare raw coefficient magnitudes across differently scaled outcome distributions as if they were a common practical effect.

## Interpretation

- Peer disagreement is positively associated with oracle action mismatch within worlds in all 12 development cells.
- Oracle action mismatch is positively associated with exact policy regret in all 12 cells.
- Exact policy regret equals the occupancy-weighted sum of local Bellman action gaps. This is a structural performance-difference identity, not a newly discovered empirical law.
- The result supports disagreement as a candidate diagnostic signal for policy errors in this benchmark. It does not establish that disagreement is causally responsible for errors, that intervening to reduce disagreement improves decisions, or that the metric generalizes beyond this benchmark.
- The oracle has access to latent arm means and is a diagnostic reference, not a deployable baseline.

## Limitations

1. Reanalysis of v6.44; no independent seed replication.
2. Oracle labels are privileged and benchmark-specific.
3. Disagreement and mismatch are both computed from the same extracted policy maps; shared policy-map geometry remains.
4. Mismatch is measured on visited reachable states; the Bellman decomposition also accounts for fallback decisions in unvisited reachable states.
5. The 12 intervals are unadjusted exploratory cluster-bootstrap intervals.
6. The eight UCT runs within a world are dependent by design; world is the resampling cluster.
7. No causal, algorithm-superiority, canonical-baseline-fidelity, or Gaussian-likelihood-calibration claim follows.

## Validation

- v6.44 checkpoints: 1,152/1,152 hashes verified.
- Candidate records: 36,864; policy maps: 36,864; run records: 9,216.
- Maximum Bellman decomposition error: 8.326672684688674e-16.
- New v6.47 tests: 4 passed.
- Combined targeted v6.41/v6.44/v6.45/v6.46/v6.47 tests: 16 passed.
- `compileall` for `src`, `tests`, and `experiments`: passed.
- Full integrated test suite: **NOT VERIFIED**.

## Gate status

No gate promoted. G0 external mathematical/statistical review outstanding; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 not frozen. No confirmatory seed manifest generated.

## Next

Do not tune on v6.44–v6.47. Obtain external review, then design a preregistered fresh-seed confirmatory study with one primary estimand, a multiplicity procedure, a held-out validation plan, and an intervention experiment if making a causal claim about disagreement-guided search.
