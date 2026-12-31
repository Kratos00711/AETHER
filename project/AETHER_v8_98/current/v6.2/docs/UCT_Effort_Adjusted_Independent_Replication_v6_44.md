# AETHER v6.44 — checkpointed effort-adjusted UCT replication

**Classification:** fresh-seed development replication; exploratory; not confirmatory.

## Motivation

v6.41 found a within-world association between run-level policy disagreement and exact policy regret, but it was a deterministic reanalysis of the v6.40 replay. v6.43 proposed 96 independent latent worlds per depth × reward-model stratum to target a pilot-based maximum 95% world-cluster bootstrap correlation-interval half-width of 0.07. v6.44 executes that scale on a new deterministic seed namespace and records complete policy/visitation data.

## Design

- Depths: 3 and 4.
- Reward models: correlated Gaussian and uncorrelated Uniform.
- Independent latent worlds: 96 per depth × reward-model stratum; 384 unique worlds total.
- Exploration coefficients: frozen at 0.5, √2, and 2.0; no retuning.
- Search replicates: 8 per world × coefficient.
- Candidate state-actions per replicate: 4 height-1 leaves.
- Checkpoint units: 1,152 = 2 depths × 2 reward models × 96 worlds × 3 coefficients.
- Candidate-level UCT searches/records: 36,864.
- Run bundles (one replicate × four candidate leaves): 9,216.
- Policy maps: 36,864.
- Each checkpoint unit stores 32 candidate records and 32 complete policy maps.
- The same latent world is paired across the three exploration coefficients within a depth × reward-model stratum. Search RNG streams are distinct across coefficient, leaf, and replicate.
- v6.44 uses a new seed namespace; a 36,864-entry explicit seed ledger is stored at `results/dev/uct_v6_44_seed_ledger.json`.

The reward-model parameters and UCT sampler semantics are inherited from the verified v6.40 benchmark implementation. The exploration grid and LEFT fallback are unchanged. Per-candidate rollout budgets remain `4 × 2^depth` (32 at depth 3; 64 at depth 4).

## Checkpoint and recovery protocol

A unit is written to a temporary file, flushed, fsynced, and atomically renamed. It is read back and checked for the exact 32 candidate records, 32 policy maps, unique `(replicate, leaf_key)` keys, and matching candidate/policy keys before manifest registration. The manifest records each unit's SHA-256. Resume revalidates completed units and reconciles the crash window where a checkpoint file was committed but the manifest update was interrupted.

During execution, one orchestration attempt was interrupted after 1,131 units had been registered; one additional atomically written unit was present but not yet registered. The recovery path verified and registered that orphan, completed the remaining units, and then independently verified all 1,152 unit hashes and expected record counts. No incomplete unit was included in analysis.

## Run-level analysis

For each replicate, leave-one-run-out disagreement is computed against the other seven search streams in the same world and coefficient, on commonly visited states, separately for each of the four candidate leaves, then averaged across leaves. Run-level regret is the mean exact policy regret across those same four candidate leaves.

For each of the 12 depth × reward-model × coefficient cells, both outcome and predictors are demeaned within each independent world. A standardized multiple regression estimates the within-world association between regret and disagreement while controlling for:

1. mean retained UCT tree-node count across the four candidate searches;
2. mean sampling wall-clock time across the four candidate searches.

The disagreement coefficient is standardized using the full-sample within-world standard deviation. Uncertainty is estimated with 2,000 nonparametric world-cluster bootstrap draws; all eight dependent run records are retained within each sampled world. The same full-sample scaling is held fixed across bootstrap draws.

Actual tree-simulation count has no within-world replicate variation in this design (it is 32 at depth 3 and 64 at depth 4), so it cannot explain run-to-run regret differences and is omitted from the within-world regression. Visitation coverage is near ceiling (mean 0.9998–1.0000 at depth 3 and 0.9956–0.9997 at depth 4, depending on condition); it varies across runs in some depth-4 cells but has insufficient stable within-world variation for a common, numerically stable adjustment across all 12 cells. Coverage is retained and reported descriptively, not silently treated as a universal covariate.

## Results

All 12 standardized disagreement coefficients are positive, and all 12 exploratory 95% world-cluster bootstrap intervals exclude zero.

| Depth | Reward model | c | Mean exact policy regret | Standardized disagreement coefficient | 95% cluster-bootstrap interval |
|---:|---|---:|---:|---:|---:|
| 3 | Correlated Gaussian | 0.5 | 0.051452 | 0.032108 | [0.028141, 0.036645] |
| 3 | Correlated Gaussian | √2 | 0.033851 | 0.026138 | [0.023084, 0.029459] |
| 3 | Correlated Gaussian | 2.0 | 0.027177 | 0.024730 | [0.021667, 0.027828] |
| 3 | Uncorrelated Uniform | 0.5 | 0.005544 | 0.001469 | [0.001196, 0.001733] |
| 3 | Uncorrelated Uniform | √2 | 0.005404 | 0.001654 | [0.001340, 0.001983] |
| 3 | Uncorrelated Uniform | 2.0 | 0.005597 | 0.001506 | [0.001239, 0.001772] |
| 4 | Correlated Gaussian | 0.5 | 0.099914 | 0.036547 | [0.033036, 0.040238] |
| 4 | Correlated Gaussian | √2 | 0.060985 | 0.025027 | [0.022713, 0.027610] |
| 4 | Correlated Gaussian | 2.0 | 0.052863 | 0.023483 | [0.021063, 0.025861] |
| 4 | Uncorrelated Uniform | 0.5 | 0.010172 | 0.001622 | [0.001338, 0.001899] |
| 4 | Uncorrelated Uniform | √2 | 0.009870 | 0.001410 | [0.001155, 0.001648] |
| 4 | Uncorrelated Uniform | 2.0 | 0.010213 | 0.001693 | [0.001442, 0.001965] |

Interpretation: within this benchmark and development seed family, runs with greater leave-one-out policy disagreement tend to have higher exact policy regret, even after controlling for measured tree-node count and sampling time. The magnitude differs substantially by reward model and depth. This is an observational conditional association, not a causal effect, a guarantee that reducing disagreement reduces regret, or evidence that one exploration coefficient is universally best. No coefficient was selected or changed.

## Important limitations

- This is a development replication, not a confirmatory experiment.
- The regression controls only the measured tree-node count and sampling time. Unmeasured search-state properties may remain confounders.
- Tree-simulation count is constant within each world/condition; visitation coverage is near-ceiling and not a stable common adjustment across every cell.
- The 12 condition-level intervals are exploratory and not adjusted for multiplicity.
- The run-level disagreement score and regret both derive from the same extracted policies; they are not independent measurements.
- Wall-clock time is machine/runtime dependent.
- The benchmark does not establish canonical baseline fidelity, Gaussian rollout-likelihood calibration, or AETHER superiority.
- Full integrated test suite remains NOT VERIFIED.

## Validation

- Checkpoint units: 1,152/1,152 verified.
- Candidate records: 36,864.
- Policy maps: 36,864.
- Run-level records: 9,216.
- Explicit search-seed ledger: 36,864 unique seeds; SHA-256 recorded in result JSON.
- Targeted tests: 49 passed.
- Python compilation: passed.
- Full integrated test suite: NOT VERIFIED.

## Reproduction

Run one checkpoint unit:

```bash
PYTHONPATH=src python experiments/uct_checkpointed_replication_v644.py \
  --depth 3 --reward-model correlated_gaussian --world-index 0 --coefficient-index 0
```

The unit is idempotent. The full grid can be resumed by iterating depth, reward model, world index 0–95, and coefficient index 0–2. After all units are present and verified, run:

```bash
PYTHONPATH=src python experiments/uct_effort_adjusted_replication_analysis_v644.py
```

The manifest is marked complete only after all unit hashes, record counts, and analysis outputs pass validation.
