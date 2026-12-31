"""Contextual Dirichlet opponent model for Arena-N."""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.float64]


@dataclass
class DirichletOpponentModel:
    prior: tuple[float, ...] = (1.0, 1.0, 1.0, 1.0, 1.0)
    forgetting: float = 1.0

    def __post_init__(self) -> None:
        if any(isinstance(x, (bool, np.bool_)) for x in self.prior):
            raise ValueError("prior concentrations must be numeric, not boolean")
        p = np.asarray(self.prior, dtype=float)
        if p.shape != (5,) or not np.all(np.isfinite(p)) or np.any(p <= 0):
            raise ValueError("prior must contain five positive finite concentrations")
        if isinstance(self.forgetting, (bool, np.bool_)) or not np.isfinite(self.forgetting) or not 0 < self.forgetting <= 1:
            raise ValueError("forgetting must be in (0, 1]")
        self.counts = np.zeros((6, 5), dtype=np.float64)

    def update(self, boss_action: int, player_action: int, weight: float = 1.0) -> None:
        if (isinstance(boss_action, (bool, np.bool_)) or
                isinstance(player_action, (bool, np.bool_)) or
                not isinstance(boss_action, (int, np.integer)) or
                not isinstance(player_action, (int, np.integer)) or
                boss_action not in range(6) or player_action not in range(5)):
            raise ValueError("action index out of range")
        if isinstance(weight, (bool, np.bool_)) or not np.isfinite(weight) or weight < 0:
            raise ValueError("weight must be finite and non-negative")
        self.counts *= self.forgetting
        self.counts[boss_action, player_action] += weight

    def parameters(self) -> FloatArray:
        return np.asarray(self.prior, dtype=float)[None, :] + self.counts

    def mean(self) -> FloatArray:
        a = self.parameters()
        return a / a.sum(axis=1, keepdims=True)

    def sample(self, n: int, rng: np.random.Generator) -> FloatArray:
        if isinstance(n, bool) or not isinstance(n, int) or n < 1:
            raise ValueError("n must be a positive integer")
        alpha = self.parameters()
        return np.stack([rng.dirichlet(alpha[i], size=n) for i in range(6)], axis=1)

    def entropy(self) -> float:
        p = self.mean()
        return float(np.mean(-np.sum(p * np.log(np.clip(p, 1e-15, 1)), axis=1)))
