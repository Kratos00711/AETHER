"""One-step information-directed sampling baseline for the T1 benchmark."""
from __future__ import annotations
from dataclasses import dataclass
import math
import numpy as np
from scipy.special import digamma
from aether.envs.t1_repeated_game import T1Config
from aether.estimators.uncertainty import posterior_parameters, posterior_mean_action_values


@dataclass(frozen=True)
class IDSDecision:
    action: int
    information_gain: tuple[float, float, float]
    expected_regret: tuple[float, float, float]
    information_ratio: tuple[float, float, float]


def dirichlet_categorical_information_gain(alpha: np.ndarray) -> float:
    """Mutual information I(theta; response) for theta~Dirichlet(alpha)."""
    a = np.asarray(alpha, dtype=float)
    if a.ndim != 1 or len(a) < 2 or not np.all(np.isfinite(a)) or np.any(a <= 0):
        raise ValueError("alpha must be a finite positive vector")
    total = float(a.sum())
    mean = a / total
    predictive_entropy = -float(np.sum(mean * np.log(mean)))
    expected_entropy = float(digamma(total + 1.0) - np.sum(mean * digamma(a + 1.0)))
    info = predictive_entropy - expected_entropy
    if info < -1e-10:
        raise ArithmeticError("Dirichlet information gain became materially negative")
    return max(0.0, info)


def select_ids_action(config: T1Config, counts=(0,) * 9) -> IDSDecision:
    """Select the action minimizing squared Bayes regret / information gain.

    The one-step IDS baseline uses exact Dirichlet mutual information for the
    action-conditioned response row and analytic posterior-predictive Q values.
    It is a baseline policy, not a multi-step optimal IDS implementation.
    """
    c = np.asarray(tuple(counts), dtype=np.int64)
    if c.shape != (9,) or np.any(c < 0):
        raise ValueError("counts must contain nine non-negative integers")
    alpha = posterior_parameters(config, c).reshape(3, 3)
    qbar = posterior_mean_action_values(config, c)
    best = float(np.max(qbar))
    regrets = np.maximum(0.0, best - qbar)
    infos = np.asarray([dirichlet_categorical_information_gain(alpha[a]) for a in range(3)])
    ratios = np.full(3, np.inf, dtype=float)
    for a in range(3):
        if regrets[a] <= 1e-14:
            ratios[a] = 0.0
        elif infos[a] > 1e-14:
            ratios[a] = regrets[a] ** 2 / infos[a]
    # Deterministic tie break: larger information gain, then lower action id.
    action = min(range(3), key=lambda a: (ratios[a], -infos[a], a))
    return IDSDecision(int(action), tuple(float(x) for x in infos),
                       tuple(float(x) for x in regrets), tuple(float(x) for x in ratios))
