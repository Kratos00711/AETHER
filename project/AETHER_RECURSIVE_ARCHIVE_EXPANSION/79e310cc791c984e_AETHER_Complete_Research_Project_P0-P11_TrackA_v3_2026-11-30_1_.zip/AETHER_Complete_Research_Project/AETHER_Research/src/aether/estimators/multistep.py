"""Multi-step fixed-continuation benchmark for AETHER Phase 3.

The continuation policy is frozen as posterior-predictive greedy at every
post-root decision. The root action is forced. Conditional Q values are
computed exactly by enumerating opponent outcomes under a fixed theta; Monte
Carlo rollouts estimate the same values. This isolates finite trajectory
computation from policy-learning and Bayes-optimal planning.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable
import math

import numpy as np
import numpy.typing as npt

from aether.envs.t1_repeated_game import T1Config
from .uncertainty import posterior_parameters

FloatArray = npt.NDArray[np.float64]


def _state(counts: Iterable[int]) -> tuple[int, ...]:
    raw = tuple(counts)
    if len(raw) != 9 or any(isinstance(x, (bool, np.bool_)) or
                            not isinstance(x, (int, np.integer)) or x < 0
                            for x in raw):
        raise ValueError("counts must contain nine non-negative integers")
    return tuple(int(x) for x in raw)


def _greedy_action(cfg: T1Config, state: tuple[int, ...]) -> int:
    alpha = posterior_parameters(cfg, state)
    mean = alpha / alpha.sum(axis=1, keepdims=True)
    q = np.einsum("ab,ab->a", mean, np.asarray(cfg.payoff, dtype=np.float64))
    return int(np.argmax(q))


def _draw_categorical(probabilities: np.ndarray, u: float) -> int:
    return min(int(np.searchsorted(np.cumsum(probabilities), u, side="right")), 2)


def exact_fixed_continuation_q(
    theta: npt.ArrayLike, config: T1Config, counts: Iterable[int], root_action: int,
    horizon: int,
) -> float:
    """Exact expected return for a forced root action and fixed continuation.

    At each later step, continuation chooses the posterior-predictive greedy
    action from the current observed counts. Opponent responses are integrated
    exactly under the supplied stationary theta. No simulation is used.
    """
    model = np.asarray(theta, dtype=np.float64)
    if model.shape != (3, 3) or not np.all(np.isfinite(model)):
        raise ValueError("theta must be a finite 3x3 probability matrix")
    if np.any(model < 0) or not np.allclose(model.sum(axis=1), 1.0, atol=1e-10):
        raise ValueError("theta rows must be probability vectors")
    if isinstance(root_action, bool) or root_action not in (0, 1, 2):
        raise ValueError("root_action must be 0, 1, or 2")
    if isinstance(horizon, bool) or not isinstance(horizon, int) or horizon < 1:
        raise ValueError("horizon must be a positive integer")
    initial = _state(counts)
    if sum(initial) + horizon > config.horizon:
        raise ValueError("counts plus rollout horizon exceed configured horizon")
    payoff = np.asarray(config.payoff, dtype=np.float64)

    def value(state: tuple[int, ...], remaining: int, forced: int | None) -> float:
        if remaining == 0:
            return 0.0
        action = forced if forced is not None else _greedy_action(config, state)
        total = 0.0
        start = action * 3
        for b, probability in enumerate(model[action]):
            if probability == 0:
                continue
            nxt = list(state)
            nxt[start + b] += 1
            total += float(probability) * (
                float(payoff[action, b]) + value(tuple(nxt), remaining - 1, None)
            )
        return total

    return value(initial, horizon, root_action)


@dataclass(frozen=True, slots=True)
class MultiStepRolloutTable:
    theta: FloatArray                 # (models, 3, 3)
    exact_q: FloatArray                # (models, 3)
    rewards: FloatArray                # (models, replicates, 3)
    rollout_q: FloatArray              # (models, 3)
    covariance: FloatArray             # (models, 3, 3)


def build_multistep_rollout_table(
    config: T1Config, counts: Iterable[int] = (0,) * 9, *,
    horizon: int, n_models: int = 128, n_rollouts: int = 128, seed: int = 0,
) -> MultiStepRolloutTable:
    """Generate paired multi-step trajectories and exact conditional Q values."""
    state = _state(counts)
    if isinstance(horizon, bool) or not isinstance(horizon, int) or horizon < 1:
        raise ValueError("horizon must be a positive integer")
    if sum(state) + horizon > config.horizon:
        raise ValueError("counts plus rollout horizon exceed configured horizon")
    if any(isinstance(x, bool) or not isinstance(x, int) or x < 2
           for x in (n_models, n_rollouts)):
        raise ValueError("n_models and n_rollouts must be integers >= 2")
    rng = np.random.default_rng(seed)
    alpha = posterior_parameters(config, state)
    theta = np.stack([rng.dirichlet(alpha[row], size=n_models) for row in range(3)], axis=1)
    exact = np.empty((n_models, 3), dtype=np.float64)
    rewards = np.empty((n_models, n_rollouts, 3), dtype=np.float64)
    payoff = np.asarray(config.payoff, dtype=np.float64)
    # Common random numbers: same uniforms for all forced root actions.
    uniforms = rng.random((n_models, n_rollouts, horizon))
    for m in range(n_models):
        for a0 in range(3):
            exact[m, a0] = exact_fixed_continuation_q(theta[m], config, state, a0, horizon)
            for rep in range(n_rollouts):
                cur = list(state)
                total = 0.0
                for t in range(horizon):
                    action = a0 if t == 0 else _greedy_action(config, tuple(cur))
                    b = _draw_categorical(theta[m, action], float(uniforms[m, rep, t]))
                    total += float(payoff[action, b])
                    cur[action * 3 + b] += 1
                rewards[m, rep, a0] = total
    means = rewards.mean(axis=1)
    cov = np.stack([np.cov(rewards[m], rowvar=False, ddof=1) for m in range(n_models)])
    return MultiStepRolloutTable(theta, exact, rewards, means, cov)


@dataclass(frozen=True, slots=True)
class MultiStepDiagnostics:
    mean_absolute_q_error: float
    conditional_rollout_regret: float
    selection_error_rate: float
    mean_off_diagonal_covariance: float
    exact_posterior_sample_q: tuple[float, float, float]
    estimated_posterior_sample_q: tuple[float, float, float]


def diagnose_multistep_table(table: MultiStepRolloutTable) -> MultiStepDiagnostics:
    """Compare rollout estimates to exact Q on the same sampled posterior models.

    The regret is conditional on the finite posterior-model sample: the
    estimated action is evaluated using exact conditional Q averaged over
    those same models. Posterior integration error is therefore not conflated
    with trajectory Monte Carlo error.
    """
    if table.exact_q.ndim != 2 or table.exact_q.shape[1] != 3:
        raise ValueError("exact_q must have shape (models, 3)")
    if table.rollout_q.shape != table.exact_q.shape or table.rewards.ndim != 3:
        raise ValueError("rollout table arrays have inconsistent shapes")
    qbar = table.exact_q.mean(axis=0)
    qhat = table.rollout_q.mean(axis=0)
    chosen = int(np.argmax(qhat))
    regret = float(np.max(qbar) - qbar[chosen])
    return MultiStepDiagnostics(
        mean_absolute_q_error=float(np.mean(np.abs(table.rollout_q - table.exact_q))),
        conditional_rollout_regret=max(0.0, regret),
        selection_error_rate=float(np.mean(np.argmax(table.rollout_q, axis=1) !=
                                           np.argmax(table.exact_q, axis=1))),
        mean_off_diagonal_covariance=float(np.mean([
            table.covariance[:, 0, 1].mean(), table.covariance[:, 0, 2].mean(),
            table.covariance[:, 1, 2].mean()])),
        exact_posterior_sample_q=tuple(float(x) for x in qbar),
        estimated_posterior_sample_q=tuple(float(x) for x in qhat),
    )
