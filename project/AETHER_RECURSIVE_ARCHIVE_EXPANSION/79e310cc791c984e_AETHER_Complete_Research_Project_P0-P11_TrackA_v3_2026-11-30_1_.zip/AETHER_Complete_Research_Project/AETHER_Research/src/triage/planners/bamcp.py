"""B8: compact BAMCP-style posterior-sampling MCTS baseline for T1.

Each simulation samples one opponent response model from the current Dirichlet
posterior and holds it fixed for the simulated trajectory. Tree nodes are keyed
by the observable count-state, so simulated observations update the belief state
and influence subsequent action selection. This is a finite-horizon BAMCP-style
baseline, not a claim of a production-grade general BAMCP implementation.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import math
from typing import Iterable

import numpy as np

from aether.envs.t1_repeated_game import T1Config
from aether.estimators.uncertainty import posterior_parameters


@dataclass
class _Node:
    visits: int = 0
    action_visits: np.ndarray = field(default_factory=lambda: np.zeros(3, dtype=np.int64))
    action_value_sums: np.ndarray = field(default_factory=lambda: np.zeros(3, dtype=np.float64))


@dataclass(frozen=True)
class BAMCPResult:
    action: int
    q_estimates: tuple[float, float, float]
    simulations: int
    root_visits: tuple[int, int, int]


def bamcp_action(
    config: T1Config,
    counts: Iterable[int] = (0,) * 9,
    *,
    remaining_decisions: int,
    simulations: int = 512,
    seed: int = 0,
    exploration: float = math.sqrt(2.0),
    rollout_policy: str = "posterior_mean_greedy",
    rollout_epsilon: float = 0.1,
    root_recommendation: str = "robust_child",
) -> BAMCPResult:
    """Return a root action from posterior-sampling MCTS in the belief MDP."""
    state = tuple(int(x) for x in counts)
    if len(state) != 9 or any(x < 0 for x in state):
        raise ValueError("counts must contain nine non-negative integers")
    if isinstance(remaining_decisions, bool) or not isinstance(remaining_decisions, int) or remaining_decisions < 1:
        raise ValueError("remaining_decisions must be a positive integer")
    if sum(state) + remaining_decisions > config.horizon:
        raise ValueError("observed counts + remaining decisions exceed T1 horizon")
    if isinstance(simulations, bool) or not isinstance(simulations, int) or simulations < 3:
        raise ValueError("simulations must be an integer >= 3")
    if not np.isfinite(exploration) or exploration < 0:
        raise ValueError("exploration must be finite and non-negative")
    if rollout_policy not in ("posterior_mean_greedy", "random", "epsilon_greedy"):
        raise ValueError("unknown rollout_policy")
    if not np.isfinite(rollout_epsilon) or not 0 <= rollout_epsilon <= 1:
        raise ValueError("rollout_epsilon must be in [0,1]")
    if root_recommendation not in ("robust_child", "max_mean"):
        raise ValueError("root_recommendation must be robust_child or max_mean")

    rng = np.random.default_rng(seed)
    payoff = np.asarray(config.payoff, dtype=float)
    prior = np.asarray(config.prior, dtype=float)
    nodes: dict[tuple[tuple[int, ...], int], _Node] = {}

    def select(node: _Node) -> int:
        if node.visits < 3:
            return node.visits
        bonus = exploration * np.sqrt(np.log(max(1, node.visits)) /
                                      np.maximum(1, node.action_visits))
        means = np.divide(node.action_value_sums, np.maximum(1, node.action_visits))
        return int(np.argmax(means + bonus))

    def rollout(count_vec: tuple[int, ...], remaining: int, theta: np.ndarray) -> float:
        total = 0.0
        current = count_vec
        for _ in range(remaining):
            c = np.asarray(current, dtype=np.int64).reshape(3, 3)
            alpha = prior[None, :] + c
            pred = alpha / alpha.sum(axis=1, keepdims=True)
            q = np.einsum("ij,ij->i", pred, payoff)
            greedy_action = int(np.argmax(q))
            if rollout_policy == "random":
                action = int(rng.integers(0, 3))
            elif rollout_policy == "epsilon_greedy" and rng.random() < rollout_epsilon:
                action = int(rng.integers(0, 3))
            else:
                action = greedy_action
            response = int(rng.choice(3, p=theta[action]))
            total += float(payoff[action, response])
            nxt = list(current)
            nxt[action * 3 + response] += 1
            current = tuple(nxt)
        return total

    root_key = (state, remaining_decisions)
    for _ in range(simulations):
        alpha_root = posterior_parameters(config, state)
        theta = np.stack([rng.dirichlet(alpha_root[a]) for a in range(3)])
        current = state
        remaining = remaining_decisions
        path: list[tuple[_Node, int, float]] = []
        future_return = 0.0
        while remaining > 0:
            key = (current, remaining)
            node = nodes.setdefault(key, _Node())
            action = select(node)
            response = int(rng.choice(3, p=theta[action]))
            reward = float(payoff[action, response])
            nxt = list(current)
            nxt[action * 3 + response] += 1
            next_state = tuple(nxt)
            path.append((node, action, reward))
            remaining -= 1
            if remaining == 0:
                break
            next_key = (next_state, remaining)
            if next_key not in nodes:
                future_return = rollout(next_state, remaining, theta)
                break
            current = next_state

        for node, action, reward in reversed(path):
            future_return = reward + future_return
            node.visits += 1
            node.action_visits[action] += 1
            node.action_value_sums[action] += future_return

    root = nodes[root_key]
    q = np.divide(root.action_value_sums, np.maximum(1, root.action_visits))
    # Robust-child recommendation: choose the most-visited root action; use
    # empirical value only as a deterministic tie-break (standard MCTS practice).
    if root_recommendation == "robust_child":
        action = int(max(range(3), key=lambda a: (root.action_visits[a], q[a], -a)))
    else:
        action = int(np.argmax(q))
    return BAMCPResult(action, tuple(float(x) for x in q), simulations,
                       tuple(int(x) for x in root.action_visits))
