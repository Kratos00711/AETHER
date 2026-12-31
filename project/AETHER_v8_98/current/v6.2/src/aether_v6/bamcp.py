"""Independent root-sampled BAMCP implementation for finite Beta-Bernoulli Arena-Deep.

One posterior model is sampled at the root of each simulation and held fixed
through that complete simulated episode. UCT traverses the Bayes-adaptive
history tree (sufficient statistic: posterior counts, investment mask, horizon).
New child nodes are registered before rollout so later simulations can revisit
and deepen the tree. The true world parameter is never passed to this planner.
"""
from __future__ import annotations

import math
import random

from .arena import StatefulSpec, legal_actions, transition, b1_action


def _draw_model(spec: StatefulSpec, counts, rng):
    return tuple(
        rng.betavariate(
            spec.priors[i][0] + counts[2 * i],
            spec.priors[i][1] + counts[2 * i + 1],
        )
        for i in range(len(spec.priors))
    )


def _simulate_action(spec, state, action, theta, rng):
    counts, mask = state
    i = action.context
    if action.kind == "probe":
        outcome = sum(rng.random() < theta[i] for _ in range(spec.probe_batch_size))
    elif action.kind == "harvest":
        outcome = int(rng.random() < theta[i])
    else:
        outcome = 0
    return transition(spec, state, action, outcome)


def bamcp_search(spec: StatefulSpec, counts, invested: int, remaining: int, *,
                 simulations: int, seed: int, exploration: float = 1.4):
    """Return (root action, diagnostics) from root-sampled UCT search."""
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

    root = (tuple(counts), invested, remaining)
    rng = random.Random(seed)
    stats = {}
    max_tree_depth = 0

    def rollout(state, rem, theta, rr):
        c, m = state
        ret = 0.0
        while rem > 0:
            action = b1_action(spec, c, m, rem)
            (c, m), reward = _simulate_action(spec, (c, m), action, theta, rr)
            ret += reward
            rem -= 1
        return ret

    for _ in range(simulations):
        rr = random.Random(rng.getrandbits(64))
        theta = _draw_model(spec, counts, rr)  # exactly one model per simulation
        c, m, rem = root
        path = []
        prefix = 0.0

        while rem > 0:
            state = (c, m, rem)
            actions = legal_actions(spec, m)
            node = stats.setdefault(state, {action: [0, 0.0] for action in actions})
            visits = sum(item[0] for item in node.values())
            unvisited = [action for action in actions if node[action][0] == 0]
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

            path.append((state, action, prefix))
            (c, m), reward = _simulate_action(spec, (c, m), action, theta, rr)
            prefix += reward
            rem -= 1
            max_tree_depth = max(max_tree_depth, len(path))

            if rem > 0:
                child_state = (c, m, rem)
                if child_state not in stats:
                    # Critical expansion step: register the child so later
                    # simulations can traverse it instead of rolling out at
                    # the same depth forever.
                    child_actions = legal_actions(spec, m)
                    stats[child_state] = {
                        child_action: [0, 0.0] for child_action in child_actions
                    }
                    prefix += rollout((c, m), rem, theta, rr)
                    rem = 0

        for state, action, reward_before in path:
            record = stats[state][action]
            record[0] += 1
            record[1] += prefix - reward_before

    root_stats = stats[root]
    root_action = max(
        legal_actions(spec, invested),
        key=lambda action: (
            root_stats[action][1] / root_stats[action][0]
            if root_stats[action][0] else -float("inf"),
            action.kind, action.context
        )
    )
    child_summaries = {}
    for action in legal_actions(spec, invested):
        if action.kind == "invest":
            child_state, _ = _simulate_action(spec, (tuple(counts), invested), action,
                                              tuple(0.5 for _ in spec.priors), random.Random(0))
            key = (child_state[0], child_state[1], remaining - 1)
            node = stats.get(key, {})
            child_summaries[f"{action.kind}:{action.context}"] = {
                f"{a.kind}:{a.context}": {
                    "visits": rec[0],
                    "mean_return": rec[1] / rec[0] if rec[0] else None,
                }
                for a, rec in node.items()
            }
    diagnostics = {
        "root_child_summaries": child_summaries,
        "expanded_nodes": len(stats),
        "max_tree_depth": max_tree_depth,
        "root_visits": sum(record[0] for record in root_stats.values()),
        "root_action_visits": {
            f"{action.kind}:{action.context}": record[0]
            for action, record in root_stats.items()
        },
        "root_action_mean_returns": {
            f"{action.kind}:{action.context}": (
                record[1] / record[0] if record[0] else None
            )
            for action, record in root_stats.items()
        },
    }
    return root_action, diagnostics


def bamcp_action(spec: StatefulSpec, counts, invested: int, remaining: int, *,
                 simulations: int, seed: int, exploration: float = 1.4):
    return bamcp_search(
        spec, counts, invested, remaining,
        simulations=simulations, seed=seed, exploration=exploration
    )[0]
