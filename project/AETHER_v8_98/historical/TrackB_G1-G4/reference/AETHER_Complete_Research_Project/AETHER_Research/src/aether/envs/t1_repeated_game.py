"""T1: a finite repeated game with contextual Dirichlet opponent responses.

The agent has three actions. Choosing action a selects response context a.
The opponent response b is drawn from theta[a], and only that row is observed
and updated. The agent receives the corresponding entry of the payoff matrix.
"""
from __future__ import annotations

from dataclasses import dataclass
import random
import math
from typing import Sequence

Action = int
Counts = tuple[int, ...]


def default_payoff_matrix() -> tuple[tuple[float, ...], ...]:
    """Agent-perspective cyclic payoff: win +1, draw 0, loss -1."""
    return ((0.0, -1.0, 1.0), (1.0, 0.0, -1.0), (-1.0, 1.0, 0.0))


@dataclass(frozen=True, slots=True)
class T1Config:
    horizon: int = 4
    prior: tuple[float, float, float] = (1.0, 1.0, 1.0)
    payoff: tuple[tuple[float, ...], ...] = default_payoff_matrix()

    def __post_init__(self) -> None:
        if isinstance(self.horizon, bool) or not isinstance(self.horizon, int) or self.horizon < 0:
            raise ValueError("horizon must be a non-negative integer")
        if len(self.prior) != 3 or any(isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x) or x <= 0 for x in self.prior):
            raise ValueError("prior must contain three finite, strictly positive values")
        if len(self.payoff) != 3 or any(len(row) != 3 for row in self.payoff):
            raise ValueError("payoff must be a 3x3 matrix")
        if any(isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x) for row in self.payoff for x in row):
            raise ValueError("payoff entries must be finite numeric values")


@dataclass(frozen=True, slots=True)
class StepResult:
    action: Action
    opponent_action: Action
    reward: float
    counts: Counts
    round_index: int
    done: bool


class T1RepeatedGame:
    """Sample trajectories from a fixed but initially unknown opponent model.

    A model consists of three independent categorical response rows. A model
    can be supplied explicitly for controlled tests; otherwise rows are drawn
    independently from the configured Dirichlet prior using ``random.Random``.
    """

    def __init__(self, config: T1Config | None = None, seed: int = 0,
                 opponent_model: Sequence[Sequence[float]] | None = None) -> None:
        self.config = config or T1Config()
        self._rng = random.Random(seed)
        if opponent_model is None:
            self.opponent_model = tuple(
                self._sample_dirichlet(self.config.prior) for _ in range(3)
            )
        else:
            self.opponent_model = self._validate_model(opponent_model)
        self.reset()

    def _sample_dirichlet(self, alpha: Sequence[float]) -> tuple[float, ...]:
        # Gamma(alpha, 1) normalization is a standard exact sampler for Dirichlet.
        draws = [self._rng.gammavariate(float(a), 1.0) for a in alpha]
        total = sum(draws)
        return tuple(x / total for x in draws)

    @staticmethod
    def _validate_model(model: Sequence[Sequence[float]]) -> tuple[tuple[float, ...], ...]:
        if len(model) != 3 or any(len(row) != 3 for row in model):
            raise ValueError("opponent_model must be a 3x3 matrix")
        rows = []
        for row in model:
            if any(isinstance(x, bool) for x in row):
                raise ValueError("opponent_model probabilities must be numeric, not boolean")
            vals = tuple(float(x) for x in row)
            if any(not math.isfinite(x) or x < 0 for x in vals) or abs(sum(vals) - 1.0) > 1e-10:
                raise ValueError("each opponent response row must be a finite probability vector")
            rows.append(vals)
        return tuple(rows)

    def reset(self) -> Counts:
        self.counts: Counts = (0,) * 9
        self.round_index = 0
        self.total_reward = 0.0
        return self.counts

    def step(self, action: Action) -> StepResult:
        if isinstance(action, bool) or not isinstance(action, int) or action not in (0, 1, 2):
            raise ValueError("action must be integer 0, 1, or 2")
        if self.round_index >= self.config.horizon:
            raise RuntimeError("episode is already complete; call reset()")
        probs = self.opponent_model[action]
        u = self._rng.random()
        cumulative = 0.0
        opponent_action = 2
        for b, p in enumerate(probs):
            cumulative += p
            if u < cumulative:
                opponent_action = b
                break
        updated = list(self.counts)
        updated[action * 3 + opponent_action] += 1
        self.counts = tuple(updated)
        reward = float(self.config.payoff[action][opponent_action])
        self.total_reward += reward
        self.round_index += 1
        return StepResult(action, opponent_action, reward, self.counts,
                          self.round_index, self.round_index == self.config.horizon)

    def posterior_predictive(self, action: Action) -> tuple[float, float, float]:
        """Posterior predictive response probabilities for a chosen context."""
        if isinstance(action, bool) or not isinstance(action, int) or action not in (0, 1, 2):
            raise ValueError("action must be integer 0, 1, or 2")
        row = self.counts[action * 3: action * 3 + 3]
        denom = sum(self.config.prior) + sum(row)
        return tuple((self.config.prior[b] + row[b]) / denom for b in range(3))
