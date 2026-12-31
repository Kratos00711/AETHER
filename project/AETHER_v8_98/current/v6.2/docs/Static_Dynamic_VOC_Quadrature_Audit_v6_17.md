# Static/Dynamic VOC deterministic-reference audit — v6.17

**Date:** 2026-12-02  
**Classification:** development-only numerical validation  
**Gate:** G4 remains OPEN / NOT PASSED

## Scope

The existing `GaussianBanditTree.voc` implementation estimates one-step VOC by Monte Carlo; Dynamic VOC uses nested Monte Carlo. v6.17 adds a separately implemented deterministic numerical reference for the restricted model already supported by AETHER:

- independent Gaussian leaf posterior values;
- independent Gaussian observation noise;
- a deterministic partition of leaves into root groups;
- one hypothetical noisy observation of one selected leaf.

This is a tractable special case, not a reproduction of the full Sezener & Dayan (2020) MCTS/search-graph method. It does not establish fidelity for correlated priors, stochastic transitions, rollout closures, or general search graphs.

## Reference construction

For independent normals \(X_i\sim\mathcal N(\mu_i,\sigma_i^2)\), let \(c=\max_i\mu_i\). The reference evaluates

\[
\mathbb E[\max_i X_i]
=c-\int_{-\infty}^{c}\prod_i\Phi\!\left(\frac{x-\mu_i}{\sigma_i}\right)dx
+\int_c^{\infty}\left[1-\prod_i\Phi\!\left(\frac{x-\mu_i}{\sigma_i}\right)\right]dx.
\]

The two tails are integrated separately using adaptive QUADPACK integration. This avoids subtracting two large tail probabilities in a single integral.

For a candidate leaf with prior variance \(v\) and observation-noise variance \(r\), the posterior variance after one observation is

\[
v^+=\frac{vr}{v+r},\qquad
\mu^+\sim\mathcal N\left(\mu, v-v^+\right)
\]

under the prior-predictive distribution of the observation. The reference integrates over the standardized posterior-mean innovation. For Dynamic VOC, each conditional group value \(\mathbb E[\max_i X_i\mid\mu^+]\) is evaluated with the independent CDF integral above. The outer integral is adaptive and is split at the crossing where the changed group's value meets the best unaffected root-group value; this explicitly handles the kink introduced by the maximum operator.

The code is in `src/aether_v6/voc_reference.py`. It does not call the existing nested-MC VOC estimator. `outer_order` is retained as a tolerance-control compatibility parameter; the outer integral itself is adaptive rather than Gauss-Hermite summation.

## Checks and results

Targeted tests:

- `E[max(N(0,1),N(0,1))]=1/sqrt(pi)` closed-form check;
- outer-integral tolerance stability;
- Static VOC comparison against large-sample Monte Carlo;
- Dynamic VOC comparison against independent-replicate nested Monte Carlo;
- invalid-input rejection.

**Targeted result:** 15 VOC tests passed in 11.81 seconds, including the pre-existing VOC tests and five new deterministic-reference tests.

Adaptive-reference stability for one Dynamic VOC case:

| Tolerance control (`outer_order`) | Reference |
|---:|---:|
| 40 | 0.0010307770251621884 |
| 80 | 0.0010307770251619663 |
| 160 | 0.0010307770251619663 |
| 320 | 0.0010307770251619663 |

Development cross-check against eight independent nested-MC replicates per case (6,000 outer samples per replicate):

| Case | Deterministic reference | MC mean | MC replicate SE | Difference |
|---|---:|---:|---:|---:|
| Balanced two-group | 0.0010308 | -0.0017030 | 0.0021115 | -0.0027338 |
| High observation noise | 0.0112451 | 0.0096899 | 0.0020204 | -0.0015552 |
| Three root groups | 0.0384256 | 0.0379909 | 0.0018024 | -0.0004347 |

The first case's MC mean is negative even though the population reference is positive. Its discrepancy is about 1.29 replicate standard errors, consistent with a noisy finite-sample estimator in this small-value regime; it is not clipped or concealed. The other two discrepancies are approximately 0.77 and 0.24 replicate standard errors. These are development diagnostics, not a formal coverage study or proof of unbiasedness.

Machine-readable results: `results/dev/voc_quadrature_crosscheck_v6_17.json`.

## Interpretation and remaining limitations

1. The new deterministic reference independently validates a small, well-defined Gaussian-tree special case.
2. The current Dynamic VOC nested-MC estimator is noisy when true VOC is close to zero. Replicate-level standard errors remain necessary; one raw negative estimate is not evidence that population VOC is negative.
3. The reference's adaptive error estimates are numerical diagnostics, not interval-arithmetic proofs. The test suite checks closed forms, stability and MC agreement, but does not certify every parameter regime.
4. The current experiment's fixed-budget mode is not the paper-style stop-on-nonpositive-VOC policy. These must remain separate policy conditions with actual computation counts reported.
5. No canonical paper benchmark, correlated Gaussian case, stochastic transition case, general MCTS graph, equal-wall-clock comparison, or full tuning-parity audit has been completed.

## Gate decision

**G4 remains OPEN / NOT PASSED.** This increment adds independent numerical evidence for the restricted Gaussian-tree estimator only. It does not upgrade canonical Dynamic VOC fidelity or comparative performance claims. No confirmatory seeds are generated.

## Reproduction

```bash
PYTHONPATH=src pytest -q tests/test_voc.py tests/test_voc_mc_untruncated_v65.py tests/test_voc_quadrature_reference_v617.py
```

## Primary reference

Sezener, E., & Dayan, P. (2020). *Static and Dynamic Values of Computation in MCTS*. Proceedings of UAI 2020, PMLR 124, 31–40. https://proceedings.mlr.press/v124/sezener20a.html
