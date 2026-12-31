"""Independent-stream evaluation of extracted UCT continuation policies.

This module deliberately evaluates realized terminal rewards, not oracle action
labels, exact policy regret, or latent-optimality gaps.
"""
from __future__ import annotations

import numpy as np


def evaluate_fixed_first_action(
    env,
    start_prefix: str,
    first_action: str,
    continuation_policy: dict[str, str],
    transition_uniforms: np.ndarray,
    reward_standard_normals: np.ndarray,
) -> dict:
    """Evaluate a frozen continuation policy using supplied exogenous draws.

    `transition_uniforms` has shape (episodes, remaining_depth), and
    `reward_standard_normals` has shape (episodes,). Reusing these arrays across
    policies implements common random numbers without sharing search RNG.
    """
    depth = int(env.config.depth)
    p = float(env.config.correct_transition_probability)
    if not isinstance(start_prefix, str) or any(c not in "01" for c in start_prefix):
        raise ValueError("start_prefix must be a binary path prefix")
    if len(start_prefix) >= depth:
        raise ValueError("start_prefix must be an internal state")
    if first_action not in ("LEFT", "RIGHT"):
        raise ValueError("first_action must be LEFT or RIGHT")
    if not isinstance(continuation_policy, dict):
        raise TypeError("continuation_policy must be a dict")

    u = np.asarray(transition_uniforms, dtype=float)
    z = np.asarray(reward_standard_normals, dtype=float)
    remaining = depth - len(start_prefix)
    if u.ndim != 2 or u.shape[1] != remaining or u.shape[0] < 2:
        raise ValueError("transition_uniforms must have shape (episodes>=2, remaining_depth)")
    if z.shape != (u.shape[0],):
        raise ValueError("reward_standard_normals must have shape (episodes,)")
    if not np.all(np.isfinite(u)) or np.any(u < 0.0) or np.any(u >= 1.0):
        raise ValueError("transition_uniforms must be finite values in [0, 1)")
    if not np.all(np.isfinite(z)):
        raise ValueError("reward_standard_normals must be finite")

    rewards = np.empty(u.shape[0], dtype=float)
    terminal_arms = np.empty(u.shape[0], dtype=int)
    requested_first = "0" if first_action == "LEFT" else "1"

    for episode in range(u.shape[0]):
        state = start_prefix
        for step in range(remaining):
            if step == 0:
                action = first_action
            else:
                action = continuation_policy.get(state)
                if action not in ("LEFT", "RIGHT"):
                    raise ValueError(f"continuation policy missing valid action at {state!r}")
            requested = requested_first if step == 0 else ("0" if action == "LEFT" else "1")
            other = "1" if requested == "0" else "0"
            state += requested if u[episode, step] < p else other

        arm = int(state, 2)
        terminal_arms[episode] = arm
        rewards[episode] = float(env.arm_means[arm]) + float(env.observation_noise_sd) * z[episode]

    return {
        "episodes": int(u.shape[0]),
        "mean_reward": float(np.mean(rewards)),
        "standard_error": float(np.std(rewards, ddof=1) / np.sqrt(len(rewards))),
        "sample_variance": float(np.var(rewards, ddof=1)),
        "terminal_arm_indices": terminal_arms.tolist(),
    }
