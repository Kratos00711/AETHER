# AETHER v6.27 — current continuation state

**Active development line:** v6.27  
**Active package path:** `current/v6.2/` (kept for repository continuity)

## Main result

The persistent UCT rollout sampler was audited for dependence, drift, finite-budget bias and approximate Gaussian-likelihood behaviour across tree depths 3–5 and both reward-model families.

### Implementation

- Added `src/aether_v6/rollout_diagnostics.py` with autocorrelation, approximate ESS, naive IID SE, batch-means SE, drift/trend, skewness and excess-kurtosis diagnostics.
- Added `experiments/uct_rollout_dependence_audit_v627.py`.
- Added `tests/test_rollout_diagnostics_v627.py` with IID, AR(1), trend and invalid-input cases.
- Preserved v6.26 raw calibration output unchanged.

### Development design

- Depths 3, 4, 5 (8, 16, 32 arms).
- Correlated Gaussian and uncorrelated Uniform rewards.
- One fixed latent environment per condition; eight independent UCT sampler seeds; 2,048 samples per seed.
- PST height 1; candidate leaf `("0", "LEFT")`; exploration coefficient 0.5.
- Exact finite-tree Q* used as reference.
- Corrected benchmark observation-noise parameters are variances 0.1 and 0.01.

### Main findings

- Mean absolute rollout bias increased materially at depths 4 and 5. For correlated Gaussian: 0.06018 (depth 4), 0.04569 (depth 5). For uncorrelated Uniform: 0.00843 and 0.00878.
- Estimated ESS fraction was not uniformly low (0.58–0.95), and mean lag-1 autocorrelation was small, yet material bias remained. Low lag-1 autocorrelation therefore does not establish unbiasedness or IID validity.
- Batch-means SE exceeded naive IID SE in all six conditions. Descriptive interval hit rates were poor in multiple conditions; with only eight sequences, these are not formal coverage estimates.
- Some rollout distributions showed notable skewness/excess kurtosis, especially depth-5 uncorrelated Uniform.
- The finite-budget UCT return can be biased relative to optimal continuation Q*: a larger observation variance cannot correct this mean bias.

Raw data: `current/v6.2/results/dev/uct_rollout_dependence_audit_v6_27.json`. Full analysis: `current/v6.2/docs/UCT_Rollout_Dependence_Audit_v6_27.md`.

## Validation

- Targeted UCT/PST/Gaussian/bandit-tree and diagnostics suite: **51 passed in 12.70 seconds**.
- `PYTHONPATH=src python -m compileall -q src tests`: passed.
- Full integrated suite: **NOT RUN TO COMPLETION / NOT VERIFIED**.
- No paper-scale 128-arm evaluation, tuning, confirmatory seed generation or gate promotion.

## Scientific status

The rollout-return Gaussian likelihood is **not calibrated** for the evaluated depth-4/5 settings. Do not interpret the current Gaussian posterior covariance as calibrated uncertainty after these adaptive rollout observations. Do not set likelihood variance equal to terminal reward-noise variance or simply inflate variance to hide finite-budget mean bias.

G0 awaits independent human review; G1 remains NOT PASSED; G2, G3, G4 and G5 remain OPEN; G6 is NOT FROZEN. G4 remains OPEN / NOT PASSED. No confirmatory seeds have been generated.

## Next work

1. Decompose rollout error into transition randomness, terminal reward noise, rollout-policy randomness and UCT adaptation.
2. Compare persistent adaptive UCT with frozen-policy rollout and oracle-optimal continuation controls.
3. Repeat across independent latent environments, all PST frontier leaves and multiple exploration coefficients.
4. Test whether bias correction is possible from independent training data without leaking evaluation worlds.
5. Only after mean calibration, assess posterior uncertainty calibration and VOC candidate-ranking stability.

Historical archives and all v6.26 evidence remain preserved.
