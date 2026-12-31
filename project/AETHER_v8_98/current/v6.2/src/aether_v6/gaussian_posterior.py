"""Conjugate Gaussian posterior primitives for MCTS rollout-value estimates.

A latent vector q ~ N(mu, Sigma) is observed through y = h.T q + eps,
where eps ~ N(0, noise_variance). The update is exact for known covariance
and observation noise. This module is a mathematical building block; it is
not, by itself, a complete Sezener-Dayan MCTS reproduction.
"""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np


@dataclass(frozen=True)
class GaussianPosterior:
    mean: np.ndarray
    covariance: np.ndarray

    def __post_init__(self):
        mu = np.asarray(self.mean, dtype=float)
        cov = np.asarray(self.covariance, dtype=float)
        if mu.ndim != 1 or cov.shape != (mu.size, mu.size) or mu.size == 0:
            raise ValueError("mean must be a nonempty vector and covariance a matching square matrix")
        if not np.all(np.isfinite(mu)) or not np.all(np.isfinite(cov)):
            raise ValueError("posterior parameters must be finite")
        if not np.allclose(cov, cov.T, atol=1e-11, rtol=1e-11):
            raise ValueError("covariance must be symmetric")
        eig = np.linalg.eigvalsh((cov + cov.T) / 2)
        if eig.min() < -1e-10:
            raise ValueError("covariance must be positive semidefinite")
        object.__setattr__(self, "mean", mu.copy())
        object.__setattr__(self, "covariance", ((cov + cov.T) / 2).copy())

    @property
    def dimension(self) -> int:
        return int(self.mean.size)

    def predictive(self, observation_vector, noise_variance: float) -> tuple[float, float]:
        h = _validate_h(observation_vector, self.dimension)
        r = _validate_noise(noise_variance)
        return float(h @ self.mean), float(h @ self.covariance @ h + r)

    def observe(self, observation_vector, observation: float,
                noise_variance: float) -> "GaussianPosterior":
        h = _validate_h(observation_vector, self.dimension)
        r = _validate_noise(noise_variance)
        y = float(observation)
        if not np.isfinite(y):
            raise ValueError("observation must be finite")
        cov_h = self.covariance @ h
        innovation_var = float(h @ cov_h + r)
        gain = cov_h / innovation_var
        innovation = y - float(h @ self.mean)
        new_mean = self.mean + gain * innovation
        new_cov = self.covariance - np.outer(cov_h, cov_h) / innovation_var
        # Symmetrize roundoff only; do not silently project invalid matrices.
        new_cov = (new_cov + new_cov.T) / 2
        return GaussianPosterior(new_mean, new_cov)

    def sample_observation(self, observation_vector, noise_variance: float,
                           rng: np.random.Generator) -> float:
        mean, variance = self.predictive(observation_vector, noise_variance)
        return float(rng.normal(mean, np.sqrt(variance)))


def _validate_h(value, dimension):
    h = np.asarray(value, dtype=float)
    if h.shape != (dimension,) or not np.all(np.isfinite(h)):
        raise ValueError("observation vector must be finite and match posterior dimension")
    if not np.any(h):
        raise ValueError("observation vector must be nonzero")
    return h


def _validate_noise(value):
    r = float(value)
    if not np.isfinite(r) or r <= 0:
        raise ValueError("noise variance must be finite and positive")
    return r
