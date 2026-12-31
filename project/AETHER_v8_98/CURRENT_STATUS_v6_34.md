# AETHER v6.34 — independent-seed frozen-parameter replication

**Active development line:** v6.34 (v6 lineage retained)  
**Active package path:** `current/v6.2/`  
**Classification:** development replication; not preregistered or confirmatory.

## Completed

- Added `experiments/uct_frozen_parameter_replication_v634.py` and raw output `results/dev/uct_frozen_parameter_replication_v6_34.json`.
- Froze v6.33 tuning-selected coefficients unchanged: depth-3 correlated Gaussian sqrt(2); depth-3 uncorrelated Uniform 0.5; depth-4 correlated Gaussian 2.0; depth-4 uncorrelated Uniform 0.5.
- Evaluated 24 fresh independent latent environments per condition, all four height-1 PST candidate state-actions, and the full exploration grid (0.5, sqrt(2), 2.0).
- Recorded 1,152 candidate-level rows plus rollout samples, actual UCT simulations, terminal-first-transition bypasses, tree-node counts, fallback fractions and wall-clock time.
- Added `docs/UCT_Frozen_Parameter_Replication_v6_34.md` and regression tests.

## Main finding

The frozen v6.33 choice was not the lowest mean-regret value on the fresh three-value grid in any of four depth/reward-model conditions. This is a warning about tuning instability in the current small benchmark, not a formal generalization test or universal non-transfer claim. Fresh-split winners are descriptive only and must not replace the frozen choices.

## Validation

- Targeted tests: **16 passed**.
- `compileall` for source, tests and experiments: passed.
- Full integrated suite: **NOT VERIFIED**.
- ZIP integrity and SHA-256 manifests: see workspace/package manifests.

## Limitations

24 worlds per condition remain development scale. The benchmark family is unchanged; exact latent-world policy regret is an offline diagnostic. Wall time is machine-load dependent; node counts are not byte-accurate memory; this is not canonical matched-cost parity across algorithms.

## Gate status

G0 awaits independent human review; G1 NOT PASSED; G2/G3/G5 OPEN; G4 OPEN / NOT PASSED; G6 NOT FROZEN. Adaptive rollout mean and Gaussian likelihood calibration remain unresolved. No confirmatory seeds generated. Historical P0–P11, Track A, Track B v4/v5 and earlier v6 evidence remain preserved.

## Next

Predeclare a larger development variance-decomposition experiment before collecting more tuning data. Do not retune using v6.34 outcomes. Separate between-world heterogeneity, finite-budget policy quality and evaluation noise.
