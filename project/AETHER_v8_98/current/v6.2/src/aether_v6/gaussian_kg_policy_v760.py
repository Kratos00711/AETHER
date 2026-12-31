"""Independent-normal, common-known-noise KG policy specialization (v7.60).

Source target: Frazier, Powell & Dayanik (2008), SIAM JCO 47(5),
2410-2439. This module implements the fully sequential one-step KG policy for
independent Normal arm means with a common known Normal observation-noise
variance. It is intentionally separate from the Beta-Bernoulli KG baseline.

The episode runner is a source-aligned development harness, not a reproduction
of the paper's complete 100-problem / 1e5-replication experiment or its full
competitor suite.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
from typing import Literal

import numpy as np

from .gaussian_kg_reference_v756 import gaussian_kg_indices

PolicyName = Literal["kg", "posterior_mean", "thompson", "uniform"]


@dataclass(frozen=True)
class IndependentNormalBelief:
    """Independent Normal posterior over arm means, with known observation noise."""
    mean: np.ndarray
    variance: np.ndarray
    observation_noise_variance: float

    def __post_init__(self):
        mean = np.asarray(self.mean, dtype=float)
        variance = np.asarray(self.variance, dtype=float)
        noise = float(self.observation_noise_variance)
        if mean.ndim != 1 or mean.size < 2 or variance.shape != mean.shape:
            raise ValueError("mean and variance must be matching vectors with at least two arms")
        if not np.all(np.isfinite(mean)) or not np.all(np.isfinite(variance)) or np.any(variance <= 0):
            raise ValueError("posterior means must be finite and variances positive and finite")
        if not np.isfinite(noise) or noise <= 0:
            raise ValueError("observation_noise_variance must be positive and finite")
        object.__setattr__(self, "mean", mean.copy())
        object.__setattr__(self, "variance", variance.copy())
        object.__setattr__(self, "observation_noise_variance", noise)

    @property
    def arms(self) -> int:
        return int(self.mean.size)

    def observe(self, arm: int, value: float) -> "IndependentNormalBelief":
        if isinstance(arm, bool) or not isinstance(arm, (int, np.integer)) or not 0 <= int(arm) < self.arms:
            raise ValueError("arm index is out of range")
        y = float(value)
        if not np.isfinite(y):
            raise ValueError("observation must be finite")
        i = int(arm)
        v = float(self.variance[i])
        r = self.observation_noise_variance
        post_v = (v * r) / (v + r)
        post_m = self.mean[i] + (v / (v + r)) * (y - self.mean[i])
        mean = self.mean.copy()
        variance = self.variance.copy()
        mean[i] = post_m
        variance[i] = post_v
        return IndependentNormalBelief(mean, variance, r)


def choose_gaussian_kg_action(belief: IndependentNormalBelief) -> tuple[int, np.ndarray]:
    """Choose the arm maximizing the canonical independent-normal KG factor.

    Ties resolve to the smallest arm index, matching the deterministic
    tie-breaking convention used in the source's two-alternative result.
    """
    if not isinstance(belief, IndependentNormalBelief):
        raise TypeError("belief must be IndependentNormalBelief")
    indices = gaussian_kg_indices(
        belief.mean, belief.variance, belief.observation_noise_variance
    )
    return int(np.argmax(indices)), indices


def _stable_normal(seed: int, step: int, arm: int, stream: str) -> float:
    payload = f"aether-kg-v760:{seed}:{step}:{arm}:{stream}".encode()
    raw = hashlib.blake2b(payload, digest_size=8).digest()
    u = (int.from_bytes(raw, "big") + 0.5) / (2**64)
    # Deterministic inverse-CDF transform; clamp away from exact endpoints.
    from scipy.special import ndtri
    return float(ndtri(np.clip(u, 1e-15, 1.0 - 1e-15)))


def run_gaussian_kg_episode(
    seed: int,
    policy: PolicyName,
    *,
    arms: int = 5,
    horizon: int = 20,
    prior_mean: float = 0.0,
    prior_variance: float = 1.0,
    observation_noise_variance: float = 1.0,
) -> dict:
    """Run a fixed-measurement-budget independent-Normal R&S episode.

    Primary endpoint is terminal opportunity cost, E[max(theta)] - theta of
    the final posterior-mean recommendation. Cumulative sampling regret is
    also reported but is not the terminal-utility objective used by canonical
    fixed-budget ranking-and-selection KG.
    """
    if isinstance(seed, bool) or not isinstance(seed, (int, np.integer)) or int(seed) < 0:
        raise ValueError("seed must be a non-negative integer")
    if policy not in ("kg", "posterior_mean", "thompson", "uniform"):
        raise ValueError("unsupported Gaussian KG development policy")
    if isinstance(arms, bool) or not isinstance(arms, int) or arms < 2:
        raise ValueError("arms must be an integer >= 2")
    if isinstance(horizon, bool) or not isinstance(horizon, int) or horizon < 1:
        raise ValueError("horizon must be a positive integer")
    if not np.isfinite(prior_mean) or not np.isfinite(prior_variance) or prior_variance <= 0:
        raise ValueError("prior mean must be finite and prior variance positive")
    if not np.isfinite(observation_noise_variance) or observation_noise_variance <= 0:
        raise ValueError("observation noise variance must be positive and finite")

    seed = int(seed)
    world_rng = np.random.default_rng(np.random.SeedSequence([seed, 760, 1]))
    theta = world_rng.normal(prior_mean, np.sqrt(prior_variance), size=arms)
    latent_world_sha256 = hashlib.sha256(np.asarray(theta, dtype="<f8").tobytes()).hexdigest()
    belief = IndependentNormalBelief(
        np.full(arms, prior_mean), np.full(arms, prior_variance),
        observation_noise_variance,
    )
    policy_rng = np.random.default_rng(np.random.SeedSequence([seed, 760, 2]))
    choices: list[int] = []
    cumulative_regret = 0.0
    for step in range(horizon):
        if policy == "kg":
            action, _ = choose_gaussian_kg_action(belief)
        elif policy == "posterior_mean":
            action = int(np.argmax(belief.mean))
        elif policy == "thompson":
            draw = policy_rng.normal(belief.mean, np.sqrt(belief.variance))
            action = int(np.argmax(draw))
        else:
            action = step % arms
        noise = np.sqrt(observation_noise_variance) * _stable_normal(seed, step, action, "observation")
        observation = float(theta[action] + noise)
        belief = belief.observe(action, observation)
        choices.append(action)
        cumulative_regret += float(theta.max() - theta[action])

    recommendation = int(np.argmax(belief.mean))
    return {
        "seed": seed,
        "policy": policy,
        "arms": arms,
        "horizon": horizon,
        "prior_mean": float(prior_mean),
        "prior_variance": float(prior_variance),
        "observation_noise_variance": float(observation_noise_variance),
        "latent_world_sha256": latent_world_sha256,
        "environment_observation_stream": "blake2b(seed,step,arm,stream); common across policies for matching arm-step pairs",
        "terminal_recommendation": recommendation,
        "terminal_opportunity_cost": float(theta.max() - theta[recommendation]),
        "cumulative_sampling_regret": float(cumulative_regret),
        "choices": choices,
        "classification": "DEVELOPMENT_ONLY_SOURCE_ALIGNED_INDEPENDENT_NORMAL_KG_SPECIALIZATION",
    }
