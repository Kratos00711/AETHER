"""Root-sampled BAMCP for the delayed-commitment Arena."""
from __future__ import annotations

import math
import random

from .arena_chain import (
    ChainSpec, chain_legal_actions, chain_transition, chain_b1_action
)


def _sample_model(spec: ChainSpec, counts, rng):
    return tuple(
        rng.betavariate(spec.priors[i][0] + counts[2 * i],
                        spec.priors[i][1] + counts[2 * i + 1])
        for i in range(len(spec.priors))
    )


def _sample_transition(spec, state, action, theta, rng):
    if action.kind == "probe":
        outcome = sum(rng.random() < theta[action.context] for _ in range(spec.probe_batch_size))
    elif action.kind == "harvest":
        outcome = int(rng.random() < theta[action.context])
    else:
        outcome = 0
    return chain_transition(spec, state, action, outcome)


def bamcp_chain_search(spec: ChainSpec, state, remaining: int, *, simulations: int,
                      seed: int, exploration: float = 1.4):
    if (isinstance(simulations, bool) or not isinstance(simulations, int)
            or simulations < 1):
        raise ValueError("simulations must be a positive integer")
    if isinstance(remaining, bool) or not isinstance(remaining, int) or remaining < 1:
        raise ValueError("remaining must be a positive integer")
    if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
        raise ValueError("seed must be a non-negative integer")
    if not math.isfinite(exploration) or exploration < 0:
        raise ValueError("exploration must be finite and nonnegative")
    if spec.learning_rate != 1.0:
        raise ValueError("canonical static-parameter BAMCP requires learning_rate=1")

    counts, prepared, invested = state
    root = (counts, prepared, invested, remaining)
    rng = random.Random(seed)
    stats = {}
    max_tree_depth = 0

    def rollout(state_, rem, theta, rr):
        total = 0.0
        while rem > 0:
            action = chain_b1_action(spec, state_)
            state_, reward = _sample_transition(spec, state_, action, theta, rr)
            total += reward
            rem -= 1
        return total

    for _ in range(simulations):
        rr = random.Random(rng.getrandbits(64))
        theta = _sample_model(spec, counts, rr)  # one model held fixed per simulation
        c, p, inv, rem = root
        state_ = (c, p, inv)
        path = []
        prefix = 0.0

        while rem > 0:
            node_key = (state_[0], state_[1], state_[2], rem)
            actions = chain_legal_actions(spec, state_[1], state_[2])
            node = stats.setdefault(node_key, {a: [0, 0.0] for a in actions})
            visits = sum(item[0] for item in node.values())
            unvisited = [a for a in actions if node[a][0] == 0]
            if unvisited:
                action = unvisited[0]
            else:
                log_n = math.log(max(1, visits))
                action = max(
                    actions,
                    key=lambda a: (
                        node[a][1] / node[a][0]
                        + exploration * math.sqrt(log_n / node[a][0]),
                        a.kind, a.context
                    )
                )

            path.append((node_key, action, prefix))
            state_, reward = _sample_transition(spec, state_, action, theta, rr)
            prefix += reward
            rem -= 1

            max_tree_depth = max(max_tree_depth, len(path))
            if rem > 0:
                child_key = (state_[0], state_[1], state_[2], rem)
                if child_key not in stats:
                    # Register expanded child states so future simulations
                    # can traverse them and build deeper UCT search paths.
                    child_actions = chain_legal_actions(spec, state_[1], state_[2])
                    stats[child_key] = {
                        child_action: [0, 0.0] for child_action in child_actions
                    }
                    prefix += rollout(state_, rem, theta, rr)
                    rem = 0

        for node_key, action, reward_before in path:
            record = stats[node_key][action]
            record[0] += 1
            record[1] += prefix - reward_before

    root_stats = stats[root]
    root_actions = chain_legal_actions(spec, prepared, invested)
    root_action = max(
        root_actions,
        key=lambda action: (
            root_stats[action][1] / root_stats[action][0]
            if root_stats[action][0] else -float("inf"),
            action.kind, action.context
        )
    )
    diagnostics = {
        "expanded_nodes": len(stats),
        "max_tree_depth": max_tree_depth,
        "root_visits": sum(item[0] for item in root_stats.values()),
        "root_action_mean_returns": {
            f"{action.kind}:{action.context}": (
                record[1] / record[0] if record[0] else None
            )
            for action, record in root_stats.items()
        },
    }
    return root_action, diagnostics


def bamcp_chain_action(spec: ChainSpec, state, remaining: int, *, simulations: int,
                       seed: int, exploration: float = 1.4):
    return bamcp_chain_search(
        spec, state, remaining, simulations=simulations,
        seed=seed, exploration=exploration
    )[0]
