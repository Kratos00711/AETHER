# AETHER v6.35 — nested UCT policy variance decomposition

**Active development line:** v6.35 (v6 lineage retained)  
**Active package path:** `current/v6.2/`  
**Classification:** development diagnostic; not preregistered or confirmatory.

## Completed

- Added `experiments/uct_variance_decomposition_v635.py` and raw output `results/dev/uct_variance_decomposition_v6_35.json`.
- Fixed latent worlds with 4 independent UCT search streams per world/coefficient/candidate.
- Evaluated 24 worlds per depth/reward-model condition, depths 3/4, correlated Gaussian and uncorrelated Uniform, coefficients 0.5/sqrt(2)/2.0, all four height-1 candidate state-actions.
- Recorded 4,608 candidate-level rows and 1,152 world/replicate aggregate rows.
- Added nested between-world/within-world descriptive variance components and pairwise extracted-policy disagreement.
- No hyperparameter retuning and no confirmatory seed generation.

## Main finding

Search-stream randomness produces substantial extracted-policy disagreement within the same latent world (roughly 0.255–0.495 across conditions). In this development sample, c=2.0 has the lowest mean regret in three of four conditions; uncorrelated Uniform depth 4 favours sqrt(2). These are descriptive results and must not be used to select confirmatory parameters.

The method-of-moments between-world component is truncated at zero for reporting when the estimate is negative. Zero in a cell is not evidence that true environment heterogeneity is absent; four replicates per world are insufficient for precise variance-component inference.

## Validation

- Targeted regression tests: **26 passed** in 0.99s (variance-decomposition, policy-extraction, rollout-sampler, UCT MCTS and stochastic PST groups).
- `PYTHONPATH=src python -m compileall -q src tests experiments`: passed.
- Full integrated suite: NOT VERIFIED.
- ZIP integrity and manifests: see package/workspace manifests.

## Gate status

G0 awaits independent human review; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 NOT FROZEN. Adaptive rollout mean and Gaussian likelihood calibration remain unresolved. No confirmatory seeds generated. Historical P0–P11, Track A, Track B v4/v5 and earlier v6 evidence remain preserved.

## Next

Increase independent search replicates per fixed world and use a predeclared variance-component interval procedure (e.g. hierarchical bootstrap over worlds, with replicate resampling nested inside worlds). Keep the coefficient grid frozen; do not retune on v6.35 outcomes. Separately assess action disagreement and regret association.
