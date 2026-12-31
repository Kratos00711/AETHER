"""Paired true-world evaluation for delayed-commitment Arena."""
from __future__ import annotations

from .evaluation import _derive_seed, _keyed_uniform, sample_true_theta
from .arena_chain import ChainSpec, chain_transition, chain_b1_action, chain_depth_d_action, ExactChainDP
from .bamcp_chain import bamcp_chain_action


def evaluate_chain_episode(spec: ChainSpec, root_seed: int, method: str, *,
                           simulations: int = 512, depth: int = 2,
                           exploration: float = 1.4):
    theta = sample_true_theta(spec, root_seed)
    state = ((0.0,) * (2 * len(spec.priors)), 0, 0)
    total = 0.0
    dp = ExactChainDP(spec) if method == "exact_dp" else None

    for t in range(spec.horizon):
        remaining = spec.horizon - t
        if method == "b1":
            action = chain_b1_action(spec, state)
        elif method == "expectimax":
            action = chain_depth_d_action(spec, state, remaining, depth)
        elif method == "exact_dp":
            action = dp.best_action(state, remaining)
        elif method == "bamcp":
            action = bamcp_chain_action(
                spec, state, remaining, simulations=simulations,
                seed=_derive_seed(root_seed, "chain-bamcp", t),
                exploration=exploration
            )
        else:
            raise ValueError("unknown method")
        if action.kind == "probe":
            y = sum(
                _keyed_uniform(root_seed, t, action.context, "probe", replicate) < theta[action.context]
                for replicate in range(spec.probe_batch_size)
            )
        elif action.kind == "harvest":
            y = int(_keyed_uniform(root_seed, t, action.context, "harvest") < theta[action.context])
        else:
            y = 0
        state, reward = chain_transition(spec, state, action, y)
        total += reward
    return total
