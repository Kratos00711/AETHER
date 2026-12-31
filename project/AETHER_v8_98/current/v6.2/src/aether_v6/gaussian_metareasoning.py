"""Continuous-observation Gaussian metareasoning model for finite-horizon UCT.

A computation observes a linear noisy measurement of a correlated Gaussian
latent-value vector. Computations have zero immediate reward; after the finite
computation horizon, the terminal decision selects the arm with the largest
posterior mean. This is a restricted Gaussian metareasoning MDP, not a full
reproduction of Sezener & Dayan's VOC/MCTS experiment.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Hashable
import numpy as np

from .gaussian_posterior import GaussianPosterior


@dataclass(frozen=True)
class GaussianBanditState:
    """Hashable exact posterior state; no lossy covariance/mean quantization."""
    mean: tuple[float, ...]
    covariance: tuple[tuple[float, ...], ...]

    @classmethod
    def from_posterior(cls, posterior: GaussianPosterior) -> "GaussianBanditState":
        return cls(
            tuple(float(x) for x in posterior.mean),
            tuple(tuple(float(x) for x in row) for row in posterior.covariance),
        )

    def posterior(self) -> GaussianPosterior:
        return GaussianPosterior(np.asarray(self.mean), np.asarray(self.covariance))


class GaussianMetareasoningMDP:
    """Finite-horizon metareasoning MDP with continuous Gaussian observations.

    Parameters
    ----------
    prior:
        Joint Gaussian prior over the arm values.
    computations:
        Mapping from hashable computation labels to ``(h, noise_variance)``.
        A computation observes ``h @ q + Normal(0, noise_variance)``.

    The terminal value is ``max(posterior.mean)``. All computation actions have
    zero immediate reward. The UCT implementation therefore optimizes the
    expected terminal recommendation value over the supplied horizon.
    """

    def __init__(self, prior: GaussianPosterior, computations):
        if not isinstance(prior, GaussianPosterior):
            raise TypeError("prior must be a GaussianPosterior")
        if not computations:
            raise ValueError("at least one computation is required")
        normalized = {}
        for action, spec in computations.items():
            try:
                hash(action)
            except TypeError as exc:
                raise ValueError("computation labels must be hashable") from exc
            if action in normalized:
                raise ValueError("computation labels must be unique")
            if not isinstance(spec, (tuple, list)) or len(spec) != 2:
                raise ValueError("each computation must be (observation_vector, noise_variance)")
            h = np.asarray(spec[0], dtype=float)
            if h.shape != (prior.dimension,) or not np.all(np.isfinite(h)) or not np.any(h):
                raise ValueError("computation observation vectors must be finite, nonzero and dimension-matched")
            # predictive() performs the canonical positive finite noise validation.
            prior.predictive(h, spec[1])
            normalized[action] = (tuple(float(x) for x in h), float(spec[1]))
        self._actions = tuple(normalized)
        self._computations = normalized
        self._dimension = prior.dimension
        self._root = GaussianBanditState.from_posterior(prior)

    @property
    def root_state(self) -> GaussianBanditState:
        return self._root

    def actions(self, state: GaussianBanditState) -> tuple[Hashable, ...]:
        self._validate_state(state)
        return self._actions

    def sample_transition(self, state: GaussianBanditState, action: Hashable,
                          rng: np.random.Generator):
        """Sample one continuous observation and return (zero reward, posterior state)."""
        self._validate_state(state)
        if action not in self._computations:
            raise ValueError(f"unknown computation action: {action!r}")
        if not isinstance(rng, np.random.Generator):
            raise TypeError("rng must be a numpy Generator")
        h_tuple, noise = self._computations[action]
        posterior = state.posterior()
        y = posterior.sample_observation(h_tuple, noise, rng)
        updated = posterior.observe(h_tuple, y, noise)
        return 0.0, GaussianBanditState.from_posterior(updated)

    def terminal_value(self, state: GaussianBanditState) -> float:
        """Expected reward of the terminal posterior-mean recommendation."""
        self._validate_state(state)
        return float(max(state.mean))

    def _validate_state(self, state):
        if not isinstance(state, GaussianBanditState):
            raise TypeError("state must be a GaussianBanditState")
        if len(state.mean) != self._dimension or len(state.covariance) != self._dimension:
            raise ValueError("state dimension does not match this MDP")
        # Reconstruct to validate symmetry, finiteness and positive semidefiniteness.
        state.posterior()
