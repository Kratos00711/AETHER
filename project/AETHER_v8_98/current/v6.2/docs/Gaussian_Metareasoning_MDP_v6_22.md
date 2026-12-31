# Gaussian metareasoning MDP integration — v6.22

## Purpose

Connect the exact Gaussian posterior primitives (v6.21) to the generic continuous-transition UCT interface (v6.20) through a small, explicit metareasoning MDP.

## Model

The latent arm-value vector has prior

\[
q\sim\mathcal N(\mu,\Sigma).
\]

A computation action \(a\) is specified by a nonzero observation vector \(h_a\) and known noise variance \(r_a>0\). Its observation is

\[
y_a=h_a^Tq+\epsilon_a,\qquad \epsilon_a\sim\mathcal N(0,r_a).
\]

The posterior is updated by the exact linear-Gaussian conditioning equations in `gaussian_posterior.py`. Computation actions have zero immediate reward. At the finite computation horizon, the terminal decision selects the arm with largest posterior mean, so the terminal value is

\[
V_{term}(\mu,\Sigma)=\max_i\mu_i.
\]

The state stores the complete posterior mean and covariance as immutable tuples. This gives exact hash/equality semantics without lossy quantization. Continuous observations are sampled through `sample_transition`; they are not discretized.

## Implementation

- `src/aether_v6/gaussian_metareasoning.py`: `GaussianBanditState` and `GaussianMetareasoningMDP`.
- `src/aether_v6/uct_mcts.py`: existing generic finite-horizon UCT consumes the MDP through its continuous `sample_transition` interface.
- `tests/test_gaussian_metareasoning_v622.py`: posterior transition, hashability, terminal value, one-step action-value calibration and input validation.

## Validation

Targeted command:

```bash
PYTHONPATH=src pytest -q tests/test_gaussian_metareasoning_v622.py tests/test_gaussian_posterior_v621.py tests/test_uct_mcts_v620.py
```

Result: **19 passed in 4.58 seconds**.

The horizon-one UCT action values are compared against a separately seeded, vectorized 500,000-draw Gaussian reference. Root visits equal the requested simulation count. Correlated-observation posterior covariance is checked against the exact Gaussian conditioning result.

## Scope and limitations

This is a restricted Gaussian bandit metareasoning MDP with a finite fixed set of linear-Gaussian computations and terminal posterior-mean recommendation. It is not a reproduction of the full Sezener–Dayan partial-search-graph MCTS algorithm or its paper benchmark. In particular, this increment does not implement their complete search-graph state semantics, rollout policy, computation-action construction, canonical benchmark examples, or tuning/runtime protocol. UCT's generic random rollout policy is retained; no claim of canonical policy fidelity is made.

The model currently assumes known observation noise and a fixed computation menu. It does not represent computation-dependent costs, adaptive graph expansion, correlated observation noise across repeated measurements beyond what the posterior update captures, or a resource allocator.

## Gate impact

No research gate is upgraded. G0 remains open; G1 remains not passed; G2–G5 remain open/incomplete; G6 is not frozen. No confirmatory seeds are generated. This is a development-only integration and calibration result.
