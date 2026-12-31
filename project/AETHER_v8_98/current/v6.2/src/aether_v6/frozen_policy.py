"""Frozen continuation policies trained on disjoint bandit-tree worlds."""
from __future__ import annotations
from collections import Counter
from typing import Mapping
import numpy as np
from .bandit_tree import StochasticBanditTree


def exact_optimal_actions(env: StochasticBanditTree) -> dict[str, str]:
    """Return exact per-state optimal actions for one training world."""
    p = env.config.correct_transition_probability
    memo: dict[str, float] = {}
    def value(s: str) -> float:
        if len(s) == env.config.depth:
            return float(env.arm_means[int(s, 2)])
        if s not in memo:
            q = {}
            for a, bit in (("LEFT", "0"), ("RIGHT", "1")):
                other = "1" if bit == "0" else "0"
                q[a] = p * value(s + bit) + (1-p) * value(s + other)
            memo[s] = max(q.values())
        return memo[s]
    actions = {}
    for length in range(env.config.depth):
        for i in range(2**length):
            s = format(i, f"0{length}b") if length else ""
            ql = p*value(s+"0") + (1-p)*value(s+"1")
            qr = p*value(s+"1") + (1-p)*value(s+"0")
            actions[s] = "LEFT" if ql >= qr else "RIGHT"
    return actions


def train_majority_frozen_policy(training_worlds: list[StochasticBanditTree]) -> dict[str, str]:
    """Learn a fixed state->action map by majority vote over training-world oracle labels.

    This is a deliberately privileged supervised diagnostic: labels use exact latent
    training-world values, but no held-out evaluation-world information is used.
    """
    if not training_worlds:
        raise ValueError("at least one training world is required")
    labels = [exact_optimal_actions(w) for w in training_worlds]
    states = labels[0].keys()
    if any(x.keys() != labels[0].keys() for x in labels):
        raise ValueError("training worlds must share tree depth")
    policy = {}
    for s in states:
        votes = Counter(x[s] for x in labels)
        policy[s] = "LEFT" if votes["LEFT"] >= votes["RIGHT"] else "RIGHT"
    return policy


def evaluate_frozen_policy(env: StochasticBanditTree, leaf_key: tuple[str, str],
                           policy: Mapping[str, str], samples: int, seed: int,
                           noisy_reward: bool = True) -> np.ndarray:
    """Evaluate a fixed continuation map after the specified first leaf action."""
    prefix, first_action = leaf_key
    if first_action not in ("LEFT", "RIGHT") or len(prefix) >= env.config.depth:
        raise ValueError("invalid leaf state-action")
    if not isinstance(samples, int) or samples < 2:
        raise ValueError("samples must be an integer >= 2")
    rng = np.random.default_rng(seed)
    out = np.empty(samples, dtype=float)
    for j in range(samples):
        state = env.sample_transition(prefix, first_action, rng)
        while len(state) < env.config.depth:
            action = policy.get(state)
            if action not in ("LEFT", "RIGHT"):
                raise ValueError(f"policy missing valid action for state {state!r}")
            state = env.sample_transition(state, action, rng)
        arm = int(state, 2)
        out[j] = (env.sample_arm_observation(arm, rng) if noisy_reward
                  else float(env.arm_means[arm]))
    return out


def train_frozen_policy_from_arm_observations(env: StochasticBanditTree,
                                               observations_per_arm: int,
                                               seed: int) -> tuple[dict[str, str], np.ndarray]:
    """Train a same-world frozen policy from an independent noisy sample per arm.

    This is an information-rich diagnostic: it observes every arm during the
    training phase, but uses only noisy samples (not latent means). Evaluation
    must use a disjoint RNG stream. It is not a deployable exploration policy.
    """
    if not isinstance(env, StochasticBanditTree):
        raise TypeError("env must be StochasticBanditTree")
    if (not isinstance(observations_per_arm, int) or isinstance(observations_per_arm, bool)
            or observations_per_arm < 1):
        raise ValueError("observations_per_arm must be a positive integer")
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise ValueError("seed must be an integer")
    rng = np.random.default_rng(seed)
    estimates = np.empty(env.n_arms, dtype=float)
    for arm in range(env.n_arms):
        draws = [env.sample_arm_observation(arm, rng) for _ in range(observations_per_arm)]
        estimates[arm] = float(np.mean(draws))

    p = env.config.correct_transition_probability
    memo: dict[str, float] = {}
    def value(state: str) -> float:
        if len(state) == env.config.depth:
            return float(estimates[int(state, 2)])
        if state not in memo:
            memo[state] = max(
                p * value(state + "0") + (1-p) * value(state + "1"),
                p * value(state + "1") + (1-p) * value(state + "0"))
        return memo[state]
    policy: dict[str, str] = {}
    for length in range(env.config.depth):
        for i in range(2 ** length):
            state = format(i, f"0{length}b") if length else ""
            left = p * value(state + "0") + (1-p) * value(state + "1")
            right = p * value(state + "1") + (1-p) * value(state + "0")
            policy[state] = "LEFT" if left >= right else "RIGHT"
    return policy, estimates
