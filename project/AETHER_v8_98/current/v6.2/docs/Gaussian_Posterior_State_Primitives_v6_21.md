# Gaussian posterior state primitives — v6.21

## Purpose

v6.20 introduced a generic finite-state UCT reference, while explicitly noting that it was not yet source-faithful to Sezener & Dayan's continuous-observation MCTS setting. v6.21 adds an independently testable conjugate-Gaussian posterior update primitive required for a faithful model of rollout-value uncertainty.

## Model

Let the latent rollout-value vector satisfy

\[
q\sim\mathcal N(\mu,\Sigma),\qquad y=h^Tq+\epsilon,
\quad \epsilon\sim\mathcal N(0,r),\ r>0.
\]

Then

\[
\bar y=h^T\mu,\qquad s_y^2=h^T\Sigma h+r,
\]

\[
\mu'=\mu+\frac{\Sigma h}{s_y^2}(y-h^T\mu),\qquad
\Sigma'=\Sigma-\frac{(\Sigma h)(\Sigma h)^T}{s_y^2}.
\]

The implementation supports correlated as well as independent Gaussian priors and arbitrary nonzero linear observation vectors. The observation predictive distribution is sampled continuously; no observation discretization is introduced.

## Validation

`tests/test_gaussian_posterior_v621.py` checks scalar closed-form conjugacy, correlated updates against the precision-matrix formula, predictive moments, seeded sampling, positive-semidefinite covariance preservation, uncertainty reduction, and invalid-input rejection.

## Scope limitation

This is a posterior-state mathematical primitive, not a complete MCTS/UCT integration or reproduction of Sezener & Dayan (2020). In particular, it does not yet encode their partial search graph, rollout return generation, root computation policy, rollout/terminal semantics, or paper benchmark configuration. The generic finite-MDP UCT from v6.20 remains a separate reference. No Gaussian VOC UCT performance claims are made.

## Gate status

G4 remains open. No confirmatory seeds are generated.

## Reference

Sezener, E., & Dayan, P. (2020). *Static and Dynamic Values of Computation in MCTS*. UAI 2020, PMLR 124, 31–40. https://proceedings.mlr.press/v124/sezener20a.html
