# Stochastic-transition PST and VOC(phi) reference — v6.25

## Source formulation

Primary source: Sezener & Dayan (2020), *Static and Dynamic Values of Computation in MCTS*, UAI 2020, Sections 3.1, 4 and 5; Section 6.1 and Appendix D; supplementary Algorithm 1 and Appendix D.

The paper's static value recursion takes the expectation over stochastic successor states and then maximizes over the available actions at each successor. For leaf state-actions in the PST, the static value is the posterior mean of the corresponding uncertain leaf Q-value. The one-computation value is Definition 3:

\[
VOC_\phi(\omega\mid\mathcal I_t)=
\mathbb E_{O_\omega\mid\mathcal I_t}
\left[\max_{a\in A(s_\rho)}\phi_n(s_\rho,a\mid\mathcal I_t\cup\{(\omega,O_\omega)\})\right]
-\max_{a\in A(s_\rho)}\phi_n(s_\rho,a\mid\mathcal I_t).
\]

The second term is the current maximum, not the posterior value of the previously selected action. The recursion and VOC definition are implemented for a finite stochastic PST with known transition probabilities and a correlated Gaussian posterior over leaf state-action values.

## Implementation

- `src/aether_v6/stochastic_pst.py`
  - `PSTOutcome`, `StochasticPSTAction`, and `StochasticPSTNode` define stochastic successor outcomes.
  - `build_binary_stochastic_pst(height, p)` creates a binary PST with requested-child probability `p`, alternate-child probability `1-p`, and two terminal state-action leaves per state at the PST frontier.
  - `GaussianStochasticPartialSearchGraph.static_values()` implements transition expectation followed by downstream maximization.
  - `candidate_voc_phi()` estimates Definition 3 for one noisy Gaussian leaf computation and reports Monte Carlo standard error.
  - `all_candidate_voc_phi()` uses common standard-normal draws across candidates.
  - `select_best_candidate_voc_phi()` selects the largest estimated one-step VOC while preserving negative finite-MC estimates and deterministic tie order.

For a scalar observation of leaf `j`, the posterior mean vector conditional on standardized predictive observation `z` is

\[
\mu(z)=\mu+\frac{\Sigma_{:,j}}{\sqrt{\Sigma_{jj}+r}}z.
\]

Because static \(\phi\) depends on posterior means only, this affine identity permits vectorized evaluation over common predictive draws. Tests compare this vectorized route against direct scalar conjugate updates.

## Important scope boundary

This is a source-aligned static-value/VOC(phi) computational reference for a finite stochastic PST. It is not yet the complete Sezener–Dayan Algorithm 1 implementation: it does not initialize and maintain per-successor UCT trees, expand those trees, generate rollout-return observations from the bandit-tree MDP, or reproduce the paper's tuning and evaluation grid. The paper reports VOC(phi) for the stochastic bandit-tree experiment and omits VOC(psi) there because of its computational expense; this increment does not add VOC(psi) to that benchmark.

The implementation treats a candidate leaf computation as an observation of its latent Gaussian Q-value plus independent Gaussian noise. This matches the paper's observation model at the PST leaf-value abstraction, but the actual UCT rollout sampler remains to be connected and its samples are adaptive/non-stationary in the paper. We therefore do not claim complete rollout-model fidelity.

## v6.24 observation-noise parameter correction

The paper writes the correlated and uncorrelated observation-noise distributions as \(N(0,0.1)\) and \(N(0,0.01)\). The paper defines multivariate Normal notation with covariance as the second parameter, and the supplement writes Gaussian noise as \(N(0,\sigma^2)\). v6.25 therefore interprets these as variances, not standard deviations:

| Setting | Variance | Standard deviation |
|---|---:|---:|
| Correlated | 0.1 | \(\sqrt{0.1}\approx0.31623\) |
| Uncorrelated | 0.01 | 0.1 |

The v6.24 code used 0.1 and 0.01 as standard deviations, respectively. Its historical JSON result is preserved but is not valid evidence under the corrected parameter interpretation. New code exposes both `observation_noise_variance` and its derived `observation_noise_sd`; new diagnostics use a v6.25-specific output file.

## Validation

Targeted combined suite: 41 passed (stochastic PST, bandit-tree, deterministic PST, Gaussian posterior, Gaussian metareasoning and UCT regression tests). It includes:

- Hand-calculated stochastic transition backups.
- Height-4 PST with 32 frontier state-actions.
- Cross-check that a height-4 static PST populated with exact underlying bandit-tree leaf Q-values reconstructs exact environment root Q-values to 1e-12.
- VOC(phi) non-negativity in expectation within a conservative Monte Carlo error allowance.
- Vectorized posterior-mean predictions checked against direct scalar Gaussian updates.
- Common-random-number reproducibility and candidate selection.
- Empirical observation-noise variance check for the corrected uncorrelated setting.

Python compilation passed. The complete integrated suite was attempted but exceeded the 300-second execution limit after approximately 57% progress; full-suite status remains NOT VERIFIED.

## Research status

G4 remains OPEN / NOT PASSED. No confirmatory seeds were generated. Remaining work includes the paper's UCT-tree map and rollout sampler, source-faithful adaptive rollout return distributions, prior/noise hyperparameter tuning parity, paper computation budgets and replicate counts, and matched end-to-end runtime comparisons.
