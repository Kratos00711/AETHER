"""Bounded-depth Bellman lookahead for the BMPS Beta-Bernoulli task (v9.26).

This is a truncated finite-horizon DP: it searches at most `lookahead_depth`
computation decisions and uses the posterior-best-mean terminal value at the
truncation boundary. It is a development approximation, not full AETHER.
"""
from __future__ import annotations
import numpy as np
from .bmps import _validate_multi_state, _validate_cost_horizon


def choose_bounded_lookahead_action(alpha, beta, cost: float, remaining: int,
                                    *, lookahead_depth: int = 2,
                                    max_states: int = 100_000) -> dict:
    a0, b0 = _validate_multi_state(alpha, beta, integer_counts=True)
    cost, _ = _validate_cost_horizon(cost, max(1, int(remaining) + 1) if isinstance(remaining, (int, np.integer)) and not isinstance(remaining, (bool, np.bool_)) and remaining >= 0 else 1)
    if isinstance(remaining, (bool, np.bool_)) or not isinstance(remaining, (int, np.integer)) or remaining < 0:
        raise ValueError("remaining must be a non-negative integer")
    if isinstance(lookahead_depth, (bool, np.bool_)) or not isinstance(lookahead_depth, (int, np.integer)) or lookahead_depth < 1:
        raise ValueError("lookahead_depth must be a positive integer")
    if isinstance(max_states, (bool, np.bool_)) or not isinstance(max_states, (int, np.integer)) or max_states < 1:
        raise ValueError("max_states must be a positive integer")
    depth = min(int(lookahead_depth), int(remaining))
    k = len(a0); cache = {}; active = set()
    def stop_value(a, b):
        return max(x / (x + y) for x, y in zip(a, b))
    def value(a, b, d):
        key = (a, b, d)
        if key in cache: return cache[key]
        if len(cache) + len(active) >= int(max_states):
            raise RuntimeError(f"bounded lookahead state cap exceeded: {max_states}")
        active.add(key)
        try:
            best = stop_value(a, b)
            if d > 0:
                for i in range(k):
                    p = a[i] / (a[i] + b[i])
                    aa = list(a); aa[i] += 1
                    bb = list(b); bb[i] += 1
                    q = -cost + p * value(tuple(aa), b, d - 1) + (1-p) * value(a, tuple(bb), d - 1)
                    best = max(best, q)
            cache[key] = best
            return best
        finally:
            active.remove(key)
    a = tuple(map(int, a0)); b = tuple(map(int, b0))
    base = stop_value(a, b); best = base; action = None
    if depth:
        for i in range(k):
            p = a[i] / (a[i] + b[i])
            aa = list(a); aa[i] += 1
            bb = list(b); bb[i] += 1
            q = -cost + p * value(tuple(aa), b, depth - 1) + (1-p) * value(a, tuple(bb), depth - 1)
            if q > best:
                best = q; action = i
    return {
        "action": action,
        "action_label": "STOP" if action is None else f"COMPUTE_ARM_{action}",
        "bounded_value": float(best), "stop_value": float(base),
        "remaining_computations": int(remaining), "lookahead_depth_requested": int(lookahead_depth),
        "lookahead_depth_used": depth, "states_expanded": len(cache),
        "classification": "development_only_truncated_bellman_lookahead",
        "terminal_approximation": "stop at truncation boundary using max posterior arm mean",
    }
