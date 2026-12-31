"""Stochastic binary bandit-tree benchmark model.

Paper-grounded structure: Sezener & Dayan (UAI 2020), Sec. 6.1 and Appendix D.
The environment is a complete binary tree. At each internal state, LEFT/RIGHT
requests the corresponding child subtree; the requested child is reached with
probability p and the other child with probability 1-p. Terminal leaves are
noisy bandit arms with a trial-level latent mean vector.

The paper specifies an RBF kernel with scale parameter 1 but does not define
its input-coordinate convention in Appendix D. This implementation makes that
operational choice explicit: binary leaf paths are embedded as 0/1 vectors and
K_ij = exp(-||x_i-x_j||^2/(2 ell^2)), ell=1 by default. Treat this as a
reproducible operationalization, not a claim of exact author-code identity.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal
import numpy as np


@dataclass(frozen=True)
class BanditTreeConfig:
    depth: int = 7
    correct_transition_probability: float = 0.75
    reward_model: Literal["correlated_gaussian", "uncorrelated_uniform"] = "correlated_gaussian"
    correlated_mean: float = 0.5
    rbf_length_scale: float = 1.0
    correlated_observation_noise_variance: float = 0.1
    uncorrelated_low: float = 0.45
    uncorrelated_high: float = 0.55
    uncorrelated_observation_noise_variance: float = 0.01

    def __post_init__(self):
        if not isinstance(self.depth, int) or isinstance(self.depth, bool) or self.depth < 1:
            raise ValueError("depth must be a positive integer")
        p = float(self.correct_transition_probability)
        if not np.isfinite(p) or not 0.5 <= p <= 1.0:
            raise ValueError("correct_transition_probability must lie in [0.5, 1]")
        if self.reward_model not in ("correlated_gaussian", "uncorrelated_uniform"):
            raise ValueError("unknown reward_model")
        if not np.isfinite(self.rbf_length_scale) or self.rbf_length_scale <= 0:
            raise ValueError("rbf_length_scale must be finite and positive")
        if not np.isfinite(self.correlated_observation_noise_variance) or self.correlated_observation_noise_variance <= 0:
            raise ValueError("correlated observation noise variance must be positive")
        if not (np.isfinite(self.uncorrelated_low) and np.isfinite(self.uncorrelated_high)
                and self.uncorrelated_low < self.uncorrelated_high):
            raise ValueError("uncorrelated reward bounds must be finite and ordered")
        if not np.isfinite(self.uncorrelated_observation_noise_variance) or self.uncorrelated_observation_noise_variance <= 0:
            raise ValueError("uncorrelated observation noise variance must be positive")


class StochasticBanditTree:
    """One sampled bandit-tree instance with known transition model."""

    def __init__(self, config: BanditTreeConfig, arm_means: np.ndarray):
        if not isinstance(config, BanditTreeConfig):
            raise TypeError("config must be BanditTreeConfig")
        means = np.asarray(arm_means, dtype=float)
        expected = 2 ** config.depth
        if means.shape != (expected,) or not np.all(np.isfinite(means)):
            raise ValueError(f"arm_means must be a finite vector of length {expected}")
        self.config = config
        self.arm_means = means.copy()
        # Appendix D writes the observation noise as N(0, 0.1) and
        # N(0, 0.01). The paper defines Normal covariance/variance as the
        # second parameter, so these are interpreted as variances.
        self.observation_noise_variance = (config.correlated_observation_noise_variance
                                           if config.reward_model == "correlated_gaussian"
                                           else config.uncorrelated_observation_noise_variance)
        self.observation_noise_sd = float(np.sqrt(self.observation_noise_variance))

    @property
    def n_arms(self) -> int:
        return int(self.arm_means.size)

    @property
    def leaf_paths(self) -> tuple[str, ...]:
        return tuple(format(i, f"0{self.config.depth}b") for i in range(self.n_arms))

    @staticmethod
    def rbf_covariance(depth: int, length_scale: float = 1.0) -> np.ndarray:
        """Unit-amplitude RBF covariance on binary-path coordinates."""
        if not isinstance(depth, int) or isinstance(depth, bool) or depth < 1:
            raise ValueError("depth must be a positive integer")
        if not np.isfinite(length_scale) or length_scale <= 0:
            raise ValueError("length_scale must be finite and positive")
        n = 2 ** depth
        ids = np.arange(n, dtype=np.uint64)
        shifts = np.arange(depth - 1, -1, -1, dtype=np.uint64)
        coords = ((ids[:, None] >> shifts[None, :]) & 1).astype(float)
        delta = coords[:, None, :] - coords[None, :, :]
        sqdist = np.sum(delta * delta, axis=2)
        return np.exp(-0.5 * sqdist / (length_scale * length_scale))

    @classmethod
    def sample_instance(cls, config: BanditTreeConfig, rng: np.random.Generator) -> "StochasticBanditTree":
        if not isinstance(rng, np.random.Generator):
            raise TypeError("rng must be numpy Generator")
        n = 2 ** config.depth
        if config.reward_model == "correlated_gaussian":
            cov = cls.rbf_covariance(config.depth, config.rbf_length_scale)
            means = rng.multivariate_normal(np.full(n, config.correlated_mean), cov,
                                            check_valid="raise")
        else:
            means = rng.uniform(config.uncorrelated_low, config.uncorrelated_high, size=n)
        return cls(config, means)

    def sample_transition(self, state: str, action: Literal["LEFT", "RIGHT"],
                          rng: np.random.Generator) -> str:
        """Sample one edge; state is a binary prefix, root is the empty string."""
        self._validate_state(state, internal=True)
        if action not in ("LEFT", "RIGHT"):
            raise ValueError("action must be LEFT or RIGHT")
        if not isinstance(rng, np.random.Generator):
            raise TypeError("rng must be numpy Generator")
        requested = "0" if action == "LEFT" else "1"
        if rng.random() < self.config.correct_transition_probability:
            bit = requested
        else:
            bit = "1" if requested == "0" else "0"
        return state + bit

    def sample_arm_observation(self, arm_index: int, rng: np.random.Generator) -> float:
        if not isinstance(arm_index, int) or isinstance(arm_index, bool) or not 0 <= arm_index < self.n_arms:
            raise ValueError("arm_index out of range")
        if not isinstance(rng, np.random.Generator):
            raise TypeError("rng must be numpy Generator")
        return float(rng.normal(self.arm_means[arm_index], self.observation_noise_sd))

    def sample_rollout(self, start_state: str, policy, rng: np.random.Generator) -> tuple[int, float, tuple[str, ...]]:
        """Run a complete rollout using policy(prefix)->LEFT/RIGHT, return arm/reward/path."""
        self._validate_state(start_state, internal=False)
        if not callable(policy):
            raise TypeError("policy must be callable")
        state = start_state
        visited = [state]
        while len(state) < self.config.depth:
            action = policy(state)
            state = self.sample_transition(state, action, rng)
            visited.append(state)
        arm = int(state, 2)
        return arm, self.sample_arm_observation(arm, rng), tuple(visited)

    def exact_action_values(self) -> dict[str, float]:
        """Compute ground-truth optimal Q*(s_root, LEFT/RIGHT) by exact DP."""
        p = self.config.correct_transition_probability

        def value(prefix: str) -> float:
            if len(prefix) == self.config.depth:
                return float(self.arm_means[int(prefix, 2)])
            left = value(prefix + "0")
            right = value(prefix + "1")
            return max(p * left + (1 - p) * right,
                       p * right + (1 - p) * left)

        left_value = value("0")
        right_value = value("1")
        return {
            "LEFT": float(p * left_value + (1 - p) * right_value),
            "RIGHT": float(p * right_value + (1 - p) * left_value),
        }

    def leaf_state_action_values(self, pst_height: int) -> dict[tuple[str, str], float]:
        """Return true Q*(prefix, action) values for a PST cut at `pst_height`.

        The returned leaf state-actions are all binary prefixes of length
        `pst_height` paired with LEFT/RIGHT. Values include the remaining
        stochastic transitions and optimal downstream choices to terminal
        bandit arms. Requires 1 <= pst_height < environment depth.
        """
        from functools import lru_cache
        if (not isinstance(pst_height, int) or isinstance(pst_height, bool)
                or not 1 <= pst_height < self.config.depth):
            raise ValueError("pst_height must be an integer in [1, depth-1]")
        p = self.config.correct_transition_probability

        @lru_cache(maxsize=None)
        def state_value(prefix: str) -> float:
            if len(prefix) == self.config.depth:
                return float(self.arm_means[int(prefix, 2)])
            return max(action_value(prefix, "LEFT"), action_value(prefix, "RIGHT"))

        @lru_cache(maxsize=None)
        def action_value(prefix: str, action: str) -> float:
            requested = "0" if action == "LEFT" else "1"
            other = "1" if requested == "0" else "0"
            return float(p * state_value(prefix + requested)
                         + (1.0 - p) * state_value(prefix + other))

        return {(format(i, f"0{pst_height}b"), action):
                action_value(format(i, f"0{pst_height}b"), action)
                for i in range(2 ** pst_height) for action in ("LEFT", "RIGHT")}

    def exact_optimal_root_action(self) -> str:
        q = self.exact_action_values()
        return "LEFT" if q["LEFT"] >= q["RIGHT"] else "RIGHT"

    def objective_simple_regret(self, chosen_action: str) -> float:
        if chosen_action not in ("LEFT", "RIGHT"):
            raise ValueError("chosen_action must be LEFT or RIGHT")
        q = self.exact_action_values()
        return float(max(q.values()) - q[chosen_action])

    def _validate_state(self, state: str, *, internal: bool):
        if not isinstance(state, str) or any(c not in "01" for c in state):
            raise ValueError("state must be a binary path prefix")
        if len(state) > self.config.depth or (internal and len(state) >= self.config.depth):
            raise ValueError("state depth is invalid for this operation")


def sample_bandit_tree(config: BanditTreeConfig, seed: int) -> StochasticBanditTree:
    """Convenience deterministic instance factory from an integer seed."""
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise ValueError("seed must be an integer")
    return StochasticBanditTree.sample_instance(config, np.random.default_rng(seed))
