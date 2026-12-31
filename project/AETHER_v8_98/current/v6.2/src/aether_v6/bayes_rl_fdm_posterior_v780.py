"""FDM-aware posterior adapter for v7.80.

Unlike the earlier strictly-positive Dirichlet adapter, this adapter preserves
structural zeros from BBRL FDM benchmark rows. It deliberately implements the
small duck-typed surface consumed by the independent BEB/SBOSS/BFS3 reference
agents; it does not claim BBRL C++ parity.
"""
from __future__ import annotations
import math
import random
from typing import Sequence


class FDMDirichletPosterior:
    def __init__(self, prior: Sequence, rewards: Sequence, counts: Sequence | None = None):
        self.prior = tuple(tuple(tuple(float(v) for v in row) for row in state) for state in prior)
        self.rewards = tuple(tuple(tuple(float(v) for v in row) for row in state) for state in rewards)
        self.n_states = len(self.prior)
        if self.n_states < 1 or len(self.rewards) != self.n_states:
            raise ValueError("invalid state dimensions")
        self.n_actions = len(self.prior[0])
        if self.n_actions < 1:
            raise ValueError("at least one action is required")
        for s in range(self.n_states):
            if len(self.prior[s]) != self.n_actions or len(self.rewards[s]) != self.n_actions:
                raise ValueError("action dimensions differ")
            for a in range(self.n_actions):
                alpha, reward = self.prior[s][a], self.rewards[s][a]
                if len(alpha) != self.n_states or len(reward) != self.n_states:
                    raise ValueError("successor dimensions differ")
                if any(not math.isfinite(x) or x < 0 for x in alpha) or math.fsum(alpha) <= 0:
                    raise ValueError(f"invalid FDM support at ({s},{a})")
                if any(not math.isfinite(x) for x in reward):
                    raise ValueError("rewards must be finite")
        if counts is None:
            self.counts = [[[0.0] * self.n_states for _ in range(self.n_actions)] for _ in range(self.n_states)]
        else:
            if any(isinstance(v, bool) for state in counts for row in state for v in row):
                raise ValueError("boolean transition counts are invalid")
            self.counts = [[[float(v) for v in row] for row in state] for state in counts]
            if len(self.counts) != self.n_states or any(len(st) != self.n_actions for st in self.counts) or any(len(row) != self.n_states for st in self.counts for row in st):
                raise ValueError("count dimensions differ")
            if any(not math.isfinite(v) or v < 0 for st in self.counts for row in st for v in row):
                raise ValueError("counts must be finite and nonnegative")
            for s in range(self.n_states):
                for a in range(self.n_actions):
                    if any(self.prior[s][a][j] == 0 and self.counts[s][a][j] > 0 for j in range(self.n_states)):
                        raise ValueError("observed transition contradicts structural-zero FDM support")

    @classmethod
    def from_distribution(cls, distribution, counts=None):
        return cls(distribution.transition_concentrations, distribution.rewards, counts)

    def clone(self):
        return type(self)(self.prior, self.rewards, self.counts)

    def parameters(self, s, a):
        return tuple(self.prior[s][a][j] + self.counts[s][a][j] for j in range(self.n_states))

    def mean_row(self, s, a):
        alpha = self.parameters(s, a); total = math.fsum(alpha)
        return tuple(x / total for x in alpha)

    def variance_row(self, s, a):
        alpha = self.parameters(s, a); total = math.fsum(alpha)
        return tuple(x * (total - x) / (total * total * (total + 1.0)) for x in alpha)

    def sample_row(self, s, a, rng):
        alpha = self.parameters(s, a)
        draws = [rng.gammavariate(x, 1.0) if x > 0 else 0.0 for x in alpha]
        total = math.fsum(draws)
        if not math.isfinite(total) or total <= 0:
            raise ArithmeticError("invalid FDM posterior sample")
        return tuple(x / total for x in draws)

    def update(self, s, a, next_state):
        if any(isinstance(x, bool) or not isinstance(x, int) for x in (s, a, next_state)):
            raise ValueError("indices must be integers")
        if not (0 <= s < self.n_states and 0 <= a < self.n_actions and 0 <= next_state < self.n_states):
            raise ValueError("transition index out of range")
        if self.prior[s][a][next_state] == 0:
            raise ValueError("observed transition has zero prior support")
        self.counts[s][a][next_state] += 1.0

    def expected_reward(self, s, a, row=None):
        probabilities = self.mean_row(s, a) if row is None else row
        return math.fsum(probabilities[j] * self.rewards[s][a][j] for j in range(self.n_states))

    def sample_model(self, seed):
        if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
            raise ValueError("seed must be a nonnegative integer")
        rng = random.Random(seed)
        return tuple(tuple(self.sample_row(s, a, rng) for a in range(self.n_actions)) for s in range(self.n_states))
