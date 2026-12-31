"""BFS3/FSSS with explicit Vmin/Vmax configuration (v7.85).

Algorithm 8 names Vmin and Vmax as initial bounds but does not specify their
numerical derivation in the pseudocode. A separate BFS3 study reports tuning
Vmax and fixing Vmin=0. This implementation therefore requires explicit bounds
rather than silently inferring them from reward extrema. Tree mechanics are a
versioned Python pseudocode port, not author C++ source parity.
"""
from __future__ import annotations

import math
import random
from typing import Any

from .bayes_rl_reference_baselines_v774 import BFS3Config


class BFS3FSSSExplicitBoundsAgentV785:
    algorithm_id = "BFS3_FSSS_EXPLICIT_VMAX_VMIN_V785"

    def __init__(self, posterior, config: BFS3Config, *, v_min: float, v_max: float):
        for name, value in (("v_min", v_min), ("v_max", v_max)):
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
                raise ValueError(f"{name} must be finite")
        if v_min > v_max:
            raise ValueError("v_min must be <= v_max")
        self.posterior = posterior
        self.config = config
        self.v_min = float(v_min)
        self.v_max = float(v_max)
        self.last_diagnostics: dict[str, Any] = {}

    def _fsss(self, root_state: int, sampled_model, rng: random.Random):
        p, cfg = self.posterior, self.config

        def value_bounds(_remaining: int) -> tuple[float, float]:
            return self.v_min, self.v_max

        bounds: dict[tuple[int, int], tuple[float, float]] = {}
        nodes: dict[tuple[int, int], dict[str, Any]] = {}
        expanded_nodes = 0
        cap_hit = False
        bound_updates = 0
        max_expanded_level = -1

        def ensure_bound(level: int, state: int) -> None:
            key = (level, state)
            if key not in bounds:
                bounds[key] = value_bounds(cfg.depth - (level + 1))

        def backup(state: int, level: int) -> None:
            nonlocal bound_updates
            node = nodes[(level, state)]
            q_lower, q_upper = [], []
            for samples in node["samples"]:
                low_terms, high_terms = [], []
                for successor, reward in samples:
                    lo, hi = bounds[(level + 1, successor)]
                    low_terms.append(reward + cfg.gamma * lo)
                    high_terms.append(reward + cfg.gamma * hi)
                q_lower.append(math.fsum(low_terms) / cfg.C)
                q_upper.append(math.fsum(high_terms) / cfg.C)
            node["q_lower"], node["q_upper"] = q_lower, q_upper
            new_bounds = (max(q_lower), max(q_upper))
            old_bounds = bounds.get((level, state))
            if old_bounds is not None and old_bounds != new_bounds:
                bound_updates += 1
            bounds[(level, state)] = new_bounds

        def initialise_node(state: int, level: int):
            nonlocal expanded_nodes, cap_hit, max_expanded_level
            key = (level, state)
            if key in nodes:
                return nodes[key]
            if expanded_nodes >= cfg.max_fsss_nodes:
                cap_hit = True
                return None
            expanded_nodes += 1
            max_expanded_level = max(max_expanded_level, level)
            action_samples, action_counts = [], []
            for action in range(p.n_actions):
                row, samples, counts = sampled_model[state][action], [], {}
                for _ in range(cfg.C):
                    draw, cumulative = rng.random(), 0.0
                    successor = p.n_states - 1
                    for candidate, probability in enumerate(row):
                        cumulative += probability
                        if draw < cumulative:
                            successor = candidate
                            break
                    reward = p.rewards[state][action][successor]
                    samples.append((successor, reward))
                    counts[successor] = counts.get(successor, 0) + 1
                    ensure_bound(level + 1, successor)
                action_samples.append(samples)
                action_counts.append(counts)
            node = {"samples": action_samples, "counts": action_counts,
                    "q_lower": [0.0] * p.n_actions, "q_upper": [0.0] * p.n_actions}
            nodes[key] = node
            backup(state, level)
            return node

        def rollout(state: int, level: int) -> None:
            if level >= cfg.depth:
                return
            key = (level, state)
            if key not in nodes and initialise_node(state, level) is None:
                return
            node = nodes[key]
            action = max(range(p.n_actions), key=lambda a: node["q_upper"][a])
            counts = node["counts"][action]
            successor = max(counts, key=lambda nxt: (
                (bounds[(level + 1, nxt)][1] - bounds[(level + 1, nxt)][0]) * counts[nxt], -nxt
            ))
            rollout(successor, level + 1)
            backup(state, level)

        for _ in range(cfg.K):
            rollout(root_state, 0)
        root = nodes.get((0, root_state))
        diag = {"expanded_nodes": expanded_nodes, "node_cap_hit": cap_hit,
                "bound_updates": bound_updates, "max_expanded_level": max_expanded_level}
        return (value_bounds(cfg.depth)[1] if root is None else max(root["q_upper"])), diag

    def plan(self, state: int, *, seed: int) -> int:
        p, cfg = self.posterior, self.config
        if isinstance(state, bool) or not isinstance(state, int) or not 0 <= state < p.n_states:
            raise ValueError("invalid state")
        if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
            raise ValueError("seed must be a nonnegative integer")
        rng = random.Random(seed)
        mean_rows = tuple(tuple(p.mean_row(s, a) for a in range(p.n_actions)) for s in range(p.n_states))
        sampled_model = p.sample_model(seed + 7919)
        root_q, fsss_diags, fsss_calls = [0.0] * p.n_actions, [], 0
        for action in range(p.n_actions):
            terms = []
            for _ in range(cfg.C):
                draw, cumulative = rng.random(), 0.0
                successor = p.n_states - 1
                for candidate, probability in enumerate(mean_rows[state][action]):
                    cumulative += probability
                    if draw < cumulative:
                        successor = candidate
                        break
                reward = p.rewards[state][action][successor]
                continuation, diag = self._fsss(successor, sampled_model, rng)
                terms.append(reward + cfg.gamma * continuation)
                fsss_diags.append(diag)
                fsss_calls += 1
            root_q[action] = math.fsum(terms) / cfg.C
        selected = max(range(p.n_actions), key=lambda action: root_q[action])
        self.last_diagnostics = {
            "algorithm_id": self.algorithm_id, "root_q": root_q, "K": cfg.K, "C": cfg.C,
            "depth": cfg.depth, "v_min": self.v_min, "v_max": self.v_max,
            "unseen_child_bounds": "explicit caller-supplied Vmin/Vmax",
            "posterior_model_sampled_once_per_plan": True,
            "root_successors_sampled_from_posterior_mean": True,
            "fsss_calls": fsss_calls,
            "fsss_node_count_total": sum(d["expanded_nodes"] for d in fsss_diags),
            "fsss_node_cap_hit_any": any(d["node_cap_hit"] for d in fsss_diags),
            "fsss_bound_updates_total": sum(d["bound_updates"] for d in fsss_diags),
            "fsss_max_expanded_level": max((d["max_expanded_level"] for d in fsss_diags), default=-1),
            "fsss_invocation_scope": "independent tree per root successor sample",
            "bound_scope": "shared by (depth,state) within each FSSS invocation",
            "author_cpp_parity": False,
        }
        return selected

    def observe(self, state: int, action: int, next_state: int) -> None:
        self.posterior.update(state, action, next_state)
