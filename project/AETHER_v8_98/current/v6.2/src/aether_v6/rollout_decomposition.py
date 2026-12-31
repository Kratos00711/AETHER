"""Exact/Monte-Carlo controls for decomposing bandit-tree rollout error.

The controls separate (i) first-transition variation, (ii) terminal observation
noise, and (iii) downstream policy choice. They are diagnostics for the finite
bandit-tree model, not a universal variance decomposition for arbitrary MDPs.
"""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np
from .bandit_tree import StochasticBanditTree


@dataclass(frozen=True)
class RolloutComponentSummary:
    q_star: float
    successor_values: tuple[float, ...]
    successor_probabilities: tuple[float, ...]
    transition_variance: float
    terminal_noise_variance: float
    oracle_mean_noise_free: float
    oracle_mean_noisy: float
    oracle_noise_free_variance: float
    oracle_noisy_variance: float
    oracle_policy_gap: float


def _successor(prefix: str, action: str, correct: str) -> str:
    requested = "0" if action == "LEFT" else "1"
    bit = requested if correct else ("1" if requested == "0" else "0")
    return prefix + bit


def _optimal_action(env: StochasticBanditTree, state: str) -> str:
    p = env.config.correct_transition_probability
    values = {}
    for action in ("LEFT", "RIGHT"):
        req = "0" if action == "LEFT" else "1"
        other = "1" if req == "0" else "0"
        values[action] = p * _state_value(env, state + req) + (1-p) * _state_value(env, state + other)
    return max(values, key=values.get)


def _state_value(env: StochasticBanditTree, state: str) -> float:
    if len(state) == env.config.depth:
        return float(env.arm_means[int(state, 2)])
    p = env.config.correct_transition_probability
    left = _state_value(env, state + "0")
    right = _state_value(env, state + "1")
    return max(p*left + (1-p)*right, p*right + (1-p)*left)


def _oracle_rollout(env, state, first_action, rng, noisy: bool) -> float:
    state = env.sample_transition(state, first_action, rng)
    while len(state) < env.config.depth:
        state = env.sample_transition(state, _optimal_action(env, state), rng)
    mean = float(env.arm_means[int(state, 2)])
    return env.sample_arm_observation(int(state, 2), rng) if noisy else mean


def decompose_leaf_rollout(env: StochasticBanditTree, leaf_key: tuple[str, str], *,
                           samples: int = 10000, seed: int = 0) -> RolloutComponentSummary:
    """Measure exact first-edge variance and oracle-policy reward-noise effects.

    Oracle policy is computed from the fixed evaluation environment, so this is
    an intentionally privileged diagnostic upper-reference, never a deployable
    or leakage-free learned policy baseline.
    """
    if not isinstance(env, StochasticBanditTree):
        raise TypeError("env must be StochasticBanditTree")
    prefix, action = leaf_key
    if action not in ("LEFT", "RIGHT") or len(prefix) >= env.config.depth:
        raise ValueError("invalid leaf state-action")
    if not isinstance(samples, int) or isinstance(samples, bool) or samples < 2:
        raise ValueError("samples must be an integer >= 2")
    p = env.config.correct_transition_probability
    requested = "0" if action == "LEFT" else "1"
    other = "1" if requested == "0" else "0"
    successors = (prefix + requested, prefix + other)
    probs = (p, 1-p) if p < 1 else (1.0,)
    successors = successors if p < 1 else successors[:1]
    vals = tuple(_state_value(env, s) for s in successors)
    q = float(sum(w*v for w, v in zip(probs, vals)))
    transition_var = float(sum(w*(v-q)**2 for w, v in zip(probs, vals)))
    rng = np.random.default_rng(seed)
    # Same oracle action policy and independent RNG streams; only terminal
    # observation noise differs between paired conditions.
    no_noise = np.asarray([_oracle_rollout(env, prefix, action, rng, False) for _ in range(samples)])
    noisy_rng = np.random.default_rng(seed + 1)
    noisy = np.asarray([_oracle_rollout(env, prefix, action, noisy_rng, True) for _ in range(samples)])
    return RolloutComponentSummary(
        q_star=q, successor_values=vals, successor_probabilities=tuple(probs),
        transition_variance=transition_var,
        terminal_noise_variance=float(env.observation_noise_variance),
        oracle_mean_noise_free=float(no_noise.mean()),
        oracle_mean_noisy=float(noisy.mean()),
        oracle_noise_free_variance=float(no_noise.var(ddof=1)),
        oracle_noisy_variance=float(noisy.var(ddof=1)),
        oracle_policy_gap=float(no_noise.mean()-q))
