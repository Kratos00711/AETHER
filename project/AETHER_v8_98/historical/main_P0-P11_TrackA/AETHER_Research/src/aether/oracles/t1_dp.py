"""Exact Bayes-optimal finite-horizon solver for T1.

The Bellman state is the nine contextual response counts. Dirichlet-multinomial
conjugacy gives exact one-step predictive probabilities, so no posterior Monte
Carlo approximation is used by this oracle.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
import math
from time import perf_counter
from typing import Iterable

from aether.envs.t1_repeated_game import Counts, T1Config


@dataclass(frozen=True, slots=True)
class SolveStats:
    value: float
    first_action: int | None
    reachable_states: int
    elapsed_seconds: float


def _validate_counts(counts: Iterable[int]) -> Counts:
    result = tuple(counts)
    if len(result) != 9 or any(isinstance(x, bool) or not isinstance(x, int) or x < 0 for x in result):
        raise ValueError("counts must be nine non-negative integers")
    return result


class T1ExactDP:
    """Memoized exact Bellman solver for a fixed finite horizon."""

    def __init__(self, config: T1Config | None = None) -> None:
        self.config = config or T1Config()
        self._cache = lru_cache(maxsize=None)(self._value_cached)

    def _value_cached(self, counts: Counts, remaining: int) -> float:
        if remaining == 0:
            return 0.0
        best = float("-inf")
        for action in range(3):
            row_start = action * 3
            row = counts[row_start:row_start + 3]
            denom = sum(self.config.prior) + sum(row)
            q = 0.0
            for opponent_action in range(3):
                probability = (self.config.prior[opponent_action] + row[opponent_action]) / denom
                next_counts = list(counts)
                next_counts[row_start + opponent_action] += 1
                q += probability * (
                    self.config.payoff[action][opponent_action]
                    + self._cache(tuple(next_counts), remaining - 1)
                )
            if q > best:
                best = q
        return best

    def value(self, counts: Iterable[int] = (0,) * 9, remaining: int | None = None) -> float:
        state = _validate_counts(counts)
        rem = self.config.horizon - sum(state) if remaining is None else remaining
        if isinstance(rem, bool) or not isinstance(rem, int) or rem < 0:
            raise ValueError("remaining must be a non-negative integer")
        return self._cache(state, rem)

    def action_values(self, counts: Iterable[int] = (0,) * 9,
                      remaining: int | None = None) -> tuple[float, float, float]:
        state = _validate_counts(counts)
        rem = self.config.horizon - sum(state) if remaining is None else remaining
        if isinstance(rem, bool) or not isinstance(rem, int) or rem < 0:
            raise ValueError("remaining must be a non-negative integer")
        if rem == 0:
            return (0.0, 0.0, 0.0)
        values = []
        for action in range(3):
            start = action * 3
            row = state[start:start + 3]
            denom = sum(self.config.prior) + sum(row)
            q = 0.0
            for b in range(3):
                p = (self.config.prior[b] + row[b]) / denom
                nxt = list(state)
                nxt[start + b] += 1
                q += p * (self.config.payoff[action][b] + self._cache(tuple(nxt), rem - 1))
            values.append(q)
        return tuple(values)  # type: ignore[return-value]

    def best_action(self, counts: Iterable[int] = (0,) * 9,
                    remaining: int | None = None) -> int | None:
        state = _validate_counts(counts)
        rem = self.config.horizon - sum(state) if remaining is None else remaining
        if isinstance(rem, bool) or not isinstance(rem, int) or rem < 0:
            raise ValueError("remaining must be a non-negative integer")
        if rem == 0:
            return None
        q = self.action_values(state, rem)
        return max(range(3), key=lambda a: (q[a], -a))  # deterministic lowest-index tie break

    def solve(self) -> SolveStats:
        start = perf_counter()
        root = (0,) * 9
        value = self.value(root, self.config.horizon)
        action = self.best_action(root, self.config.horizon)
        elapsed = perf_counter() - start
        return SolveStats(value, action, self._cache.cache_info().currsize, elapsed)


def _weak_compositions(total: int, dimensions: int = 9):
    """Yield all nonnegative integer vectors of length dimensions summing to total."""
    if dimensions == 1:
        yield (total,)
        return
    for first in range(total + 1):
        for tail in _weak_compositions(total - first, dimensions - 1):
            yield (first,) + tail


def solve_t1_bruteforce(config: T1Config | None = None) -> SolveStats:
    """Independent bottom-up enumeration oracle.

    Enumerates every count vector layer by layer and fills values in descending
    total-observation order. It does not call the memoized recursive solver.
    """
    cfg = config or T1Config()
    start = perf_counter()
    horizon = cfg.horizon
    values: dict[Counts, float] = {}
    # Every state with H observations has zero value; all lower layers are
    # evaluated after their successor layer is available.
    for counts in _weak_compositions(horizon, 9):
        values[counts] = 0.0
    for used in range(horizon - 1, -1, -1):
        for counts in _weak_compositions(used, 9):
            best = float("-inf")
            for action in range(3):
                start_row = action * 3
                row = counts[start_row:start_row + 3]
                denom = sum(cfg.prior) + sum(row)
                q = 0.0
                for b in range(3):
                    p = (cfg.prior[b] + row[b]) / denom
                    successor = list(counts)
                    successor[start_row + b] += 1
                    successor_tuple = tuple(successor)
                    q += p * (cfg.payoff[action][b] + values[successor_tuple])
                if q > best:
                    best = q
            values[counts] = best
    root = (0,) * 9
    root_q = []
    if horizon:
        for action in range(3):
            start_row = action * 3
            denom = sum(cfg.prior)
            q = 0.0
            for b in range(3):
                p = cfg.prior[b] / denom
                successor = [0] * 9
                successor[start_row + b] = 1
                q += p * (cfg.payoff[action][b] + values[tuple(successor)])
            root_q.append(q)
    best_action = max(range(3), key=lambda a: (root_q[a], -a)) if horizon else None
    elapsed = perf_counter() - start
    return SolveStats(values[root], best_action, len(values), elapsed)


def solve_t1_exhaustive_policy(config: T1Config | None = None) -> SolveStats:
    """Exhaustively enumerate deterministic contingent policies (horizon <= 2).

    A policy is a complete action tree indexed by observed opponent responses.
    This deliberately avoids Bellman maximization: every possible policy tree is
    constructed and evaluated by summing its outcome probabilities. It is an
    independent tiny-instance cross-check, not the scalable production oracle.
    """
    from itertools import product as cartesian_product

    cfg = config or T1Config()
    horizon = cfg.horizon
    if horizon > 2:
        raise ValueError("exhaustive policy enumeration is restricted to horizon <= 2")
    start = perf_counter()

    def policy_trees(depth: int):
        if depth == 0:
            yield None
            return
        child_trees = tuple(policy_trees(depth - 1))
        for action in range(3):
            for children in cartesian_product(child_trees, repeat=3):
                yield (action, children)

    def evaluate(policy, counts: Counts) -> float:
        if policy is None:
            return 0.0
        action, children = policy
        row_start = action * 3
        row = counts[row_start:row_start + 3]
        denominator = sum(cfg.prior) + sum(row)
        expected = 0.0
        for opponent_action in range(3):
            probability = (cfg.prior[opponent_action] + row[opponent_action]) / denominator
            next_counts = list(counts)
            next_counts[row_start + opponent_action] += 1
            expected += probability * (
                cfg.payoff[action][opponent_action]
                + evaluate(children[opponent_action], tuple(next_counts))
            )
        return expected

    best_value = float("-inf")
    best_action = None
    for policy in policy_trees(horizon):
        candidate = evaluate(policy, (0,) * 9)
        root_action = None if policy is None else policy[0]
        if candidate > best_value + 1e-15:
            best_value, best_action = candidate, root_action
        elif abs(candidate - best_value) <= 1e-15 and root_action is not None:
            if best_action is None or root_action < best_action:
                best_action = root_action
    states = math.comb(horizon + 9, 9)
    return SolveStats(0.0 if horizon == 0 else best_value, best_action,
                      states, perf_counter() - start)
