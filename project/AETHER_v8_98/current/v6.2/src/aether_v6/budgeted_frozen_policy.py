"""Budget-matched frozen continuation-policy training controls (v6.31)."""
from __future__ import annotations
from collections import defaultdict
from typing import Mapping
import numpy as np
from .bandit_tree import StochasticBanditTree


def _policy_from_means(env: StochasticBanditTree, means: np.ndarray) -> dict[str, str]:
    p = env.config.correct_transition_probability
    memo: dict[str, float] = {}
    def value(s: str) -> float:
        if len(s) == env.config.depth:
            return float(means[int(s, 2)])
        if s not in memo:
            memo[s] = max(p*value(s+'0')+(1-p)*value(s+'1'),
                          p*value(s+'1')+(1-p)*value(s+'0'))
        return memo[s]
    out = {}
    for d in range(env.config.depth):
        for i in range(2**d):
            s = format(i, f'0{d}b') if d else ''
            l = p*value(s+'0')+(1-p)*value(s+'1')
            r = p*value(s+'1')+(1-p)*value(s+'0')
            out[s] = 'LEFT' if l >= r else 'RIGHT'
    return out


def _policy_value(env: StochasticBanditTree, means: np.ndarray,
                  policy: Mapping[str, str], state: str) -> float:
    p = env.config.correct_transition_probability
    memo: dict[str, float] = {}
    def v(s: str) -> float:
        if len(s) == env.config.depth:
            return float(means[int(s, 2)])
        if s not in memo:
            a = policy.get(s)
            if a not in ('LEFT', 'RIGHT'):
                raise ValueError(f'missing action at state {s!r}')
            bit = '0' if a == 'LEFT' else '1'
            memo[s] = p*v(s+bit)+(1-p)*v(s+('1' if bit == '0' else '0'))
        return memo[s]
    return v(state)


def _disagreement_score(env: StochasticBanditTree, means: np.ndarray,
                        counts: np.ndarray, noise_sd: float) -> np.ndarray:
    base = _policy_from_means(env, means)
    score = np.zeros(env.n_arms, dtype=float)
    for arm in range(env.n_arms):
        radius = 1.96 * noise_sd / np.sqrt(counts[arm])
        for sign in (-1.0, 1.0):
            perturbed = means.copy()
            perturbed[arm] += sign*radius
            alt = _policy_from_means(env, perturbed)
            score[arm] += sum(base[s] != alt[s] for s in base)
    return score


def train_budgeted_frozen_policy(env: StochasticBanditTree, budget: int, seed: int,
                                 allocation: str = 'balanced_random'):
    """Train one frozen map with exactly `budget` noisy terminal observations.

    `policy_disagreement` is a heuristic: allocate to arms whose 95%-radius
    perturbation most often changes the currently implied DP action map.
    It is not asserted to be an optimal allocation rule.
    """
    if not isinstance(env, StochasticBanditTree):
        raise TypeError('env must be StochasticBanditTree')
    if not isinstance(budget, int) or isinstance(budget, bool) or budget < env.n_arms:
        raise ValueError('budget must be an integer >= number of arms')
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise ValueError('seed must be an integer')
    if allocation not in ('balanced_random', 'policy_disagreement'):
        raise ValueError('unknown allocation')
    rng = np.random.default_rng(seed)
    counts = np.ones(env.n_arms, dtype=int)
    sums = np.array([env.sample_arm_observation(i, rng) for i in range(env.n_arms)])
    for _ in range(budget-env.n_arms):
        means = sums/counts
        if allocation == 'balanced_random':
            least = np.flatnonzero(counts == counts.min())
            arm = int(rng.choice(least))
        else:
            scores = _disagreement_score(env, means, counts, env.observation_noise_sd)
            best = np.flatnonzero(scores == scores.max())
            if len(best) > 1:
                min_count = counts[best].min()
                best = best[counts[best] == min_count]
            arm = int(rng.choice(best))
        sums[arm] += env.sample_arm_observation(arm, rng)
        counts[arm] += 1
    estimates = sums/counts
    policy = _policy_from_means(env, estimates)
    return policy, estimates, counts


def exact_frozen_policy_value(env: StochasticBanditTree, leaf_key: tuple[str, str],
                              policy: Mapping[str, str]) -> float:
    prefix, action = leaf_key
    if action not in ('LEFT', 'RIGHT') or len(prefix) >= env.config.depth:
        raise ValueError('invalid leaf state-action')
    p = env.config.correct_transition_probability
    first = '0' if action == 'LEFT' else '1'
    other = '1' if first == '0' else '0'
    return float(p*_policy_value(env, env.arm_means, policy, prefix+first)
                 +(1-p)*_policy_value(env, env.arm_means, policy, prefix+other))
