"""Posterior uncertainty and finite-rollout estimators for the T1 one-step benchmark.

The benchmark deliberately fixes the continuation policy to terminate after the
current decision. Thus Q_a(theta) is the exact conditional expected immediate
payoff, not a learned rollout value or the Phase-1 episode value.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable
import math

import numpy as np
import numpy.typing as npt

from aether.envs.t1_repeated_game import T1Config

FloatArray = npt.NDArray[np.float64]


def _counts_array(counts: Iterable[int]) -> np.ndarray:
    raw = tuple(counts)
    if (len(raw) != 9 or any(isinstance(x, (bool, np.bool_)) or
                             not isinstance(x, (int, np.integer)) or x < 0
                             for x in raw)):
        raise ValueError("counts must contain nine non-negative integers")
    return np.asarray(raw, dtype=np.int64).reshape(3, 3)


def posterior_parameters(config: T1Config, counts: Iterable[int] = (0,) * 9) -> FloatArray:
    """Return the 3x3 posterior Dirichlet concentration matrix."""
    return np.asarray(config.prior, dtype=np.float64)[None, :] + _counts_array(counts)


def conditional_action_values(theta: npt.ArrayLike, config: T1Config | None = None) -> FloatArray:
    """Compute exact Q_a(theta)=sum_b theta[a,b] payoff[a,b] for each model."""
    cfg = config or T1Config()
    models = np.asarray(theta, dtype=np.float64)
    if models.shape[-2:] != (3, 3) or not np.all(np.isfinite(models)):
        raise ValueError("theta must have shape (..., 3, 3) and finite entries")
    if np.any(models < 0) or not np.allclose(models.sum(axis=-1), 1.0, atol=1e-10):
        raise ValueError("each theta row must be a probability vector")
    return np.einsum("...ab,ab->...a", models, np.asarray(cfg.payoff, dtype=np.float64))


def posterior_mean_action_values(config: T1Config | None = None,
                                 counts: Iterable[int] = (0,) * 9) -> FloatArray:
    """Analytic posterior mean of Q; no Monte Carlo is used."""
    cfg = config or T1Config()
    alpha = posterior_parameters(cfg, counts)
    mean_theta = alpha / alpha.sum(axis=1, keepdims=True)
    return conditional_action_values(mean_theta, cfg)


@dataclass(frozen=True, slots=True)
class CRRDiagnostics:
    """Raw and operational CRR components with an explicit edge-case status."""
    raw_computational_regret: float
    raw_evpi: float
    operational_computational_regret: float
    operational_evpi: float
    crr: float
    status: str


@dataclass(frozen=True, slots=True)
class RolloutTable:
    theta: FloatArray                 # (models, 3, 3)
    true_q: FloatArray                # (models, 3), exact conditional means
    rewards: FloatArray               # (models, rollout_replicates, 3)
    rollout_means: FloatArray         # (models, 3)
    covariance: FloatArray            # (models, 3, 3), preserves CRN covariance
    common_random_numbers: bool = True


def build_rollout_table(config: T1Config | None = None,
                        counts: Iterable[int] = (0,) * 9, *,
                        n_models: int = 256, n_rollouts: int = 64,
                        seed: int = 0, common_random_numbers: bool = True) -> RolloutTable:
    """Draw posterior models and rollouts with optional common random numbers.

    When enabled, one U(0,1) variate is reused across all actions for each
    model/replicate. When disabled, each action receives an independent
    uniform variate. The full action covariance matrix is retained in either
    case so the CRN ablation can be evaluated directly.
    """
    cfg = config or T1Config(horizon=1)
    if any(isinstance(x, bool) or not isinstance(x, int) or x <= 0
           for x in (n_models, n_rollouts)):
        raise ValueError("n_models and n_rollouts must be positive integers")
    rng = np.random.default_rng(seed)
    alpha = posterior_parameters(cfg, counts)
    theta = np.stack([rng.dirichlet(alpha[row], size=n_models) for row in range(3)], axis=1)
    true_q = conditional_action_values(theta, cfg)
    uniform_actions = 1 if common_random_numbers else 3
    uniforms = rng.random((n_models, n_rollouts, uniform_actions))
    cumulative = np.cumsum(theta, axis=-1)
    # Shape after broadcasting: (models, rollouts, actions, opponent actions).
    outcomes = (uniforms[..., None] > cumulative[:, None, :, :]).sum(axis=-1)
    outcomes = np.minimum(outcomes, 2)
    payoff = np.asarray(cfg.payoff, dtype=np.float64)
    rewards = np.take_along_axis(
        np.broadcast_to(payoff[None, None, :, :], (n_models, n_rollouts, 3, 3)),
        outcomes[..., None], axis=-1
    )[..., 0]
    means = rewards.mean(axis=1)
    covariance = np.empty((n_models, 3, 3), dtype=np.float64)
    for i in range(n_models):
        covariance[i] = np.cov(rewards[i], rowvar=False, ddof=1) if n_rollouts > 1 else np.zeros((3, 3))
    return RolloutTable(theta, true_q, rewards, means, covariance, bool(common_random_numbers))


@dataclass(frozen=True, slots=True)
class EVPIEstimates:
    plugin: float
    nested_mc: float
    split_sample: float
    posterior_mean_q: tuple[float, float, float]
    posterior_evpi_mc_reference: float


def estimate_evpi(theta_samples: npt.ArrayLike,
                  config: T1Config | None = None,
                  counts: Iterable[int] = (0,) * 9) -> EVPIEstimates:
    """Estimate one-step EVPI using an analytic posterior-mean baseline.

    Conditional Q values are exact for each supplied theta draw. Therefore the
    only Monte Carlo integration is over posterior theta. The posterior mean
    action values are available analytically from the Dirichlet model and must
    not be estimated from the same finite theta sample.

    ``split_sample`` is retained as a two-half replication diagnostic. Since
    conditional Q is exact and the baseline is analytic, averaging the two
    half-sample estimates is algebraically identical to ``nested_mc``; it is
    not an independent bias correction.
    """
    cfg = config or T1Config(horizon=1)
    theta = np.asarray(theta_samples, dtype=np.float64)
    if theta.ndim != 3 or theta.shape[1:] != (3, 3) or len(theta) < 4:
        raise ValueError("theta_samples must have shape (n>=4, 3, 3)")
    q = conditional_action_values(theta, cfg)
    analytic_mean_q = posterior_mean_action_values(cfg, counts)
    baseline = float(np.max(analytic_mean_q))
    max_q = q.max(axis=1)
    nested = float(max_q.mean() - baseline)
    # The plug-in posterior-mean model has no model uncertainty by construction.
    plugin = 0.0
    split = len(q) // 2
    first_half = float(max_q[:split].mean() - baseline)
    second_half = float(max_q[split:].mean() - baseline)
    # Weight by the actual half sizes. For odd sample counts, an unweighted
    # average of the two half means is not equal to the pooled sample mean.
    crossfit = (split * first_half + (len(q) - split) * second_half) / len(q)
    return EVPIEstimates(plugin, nested, crossfit,
                         tuple(float(x) for x in analytic_mean_q), nested)


def action_selection_regret(true_q: npt.ArrayLike, estimated_q: npt.ArrayLike) -> FloatArray:
    """Per-instance regret from selecting argmax estimated Q against true Q.

    Uses max_a Q_a - Q_{argmax estimated Q}; this is not the noisy-max proxy
    E[max Q_hat] - max E[Q_hat].
    """
    q = np.asarray(true_q, dtype=np.float64)
    qhat = np.asarray(estimated_q, dtype=np.float64)
    if q.shape != qhat.shape or q.shape[-1] != 3:
        raise ValueError("true_q and estimated_q must have matching (..., 3) shapes")
    if not np.all(np.isfinite(q)) or not np.all(np.isfinite(qhat)):
        raise ValueError("Q values must be finite")
    chosen = np.argmax(qhat, axis=-1)
    chosen_q = np.take_along_axis(q, chosen[..., None], axis=-1)[..., 0]
    regret = np.max(q, axis=-1) - chosen_q
    if np.any(regret < -1e-12):
        raise ArithmeticError("action-selection regret became negative; inspect Q/action indexing")
    return np.maximum(regret, 0.0)


def computational_regret_from_rollouts(
    table: RolloutTable,
    config: T1Config | None = None,
    counts: Iterable[int] = (0,) * 9,
) -> float:
    """Root-action computational regret under the posterior-predictive values.

    The finite-computation planner chooses one root action from the rollout
    estimates averaged across posterior models. Regret is evaluated against the
    exact posterior-predictive Q values, not against each sampled theta's
    clairvoyant best action. This isolates compute/estimation loss from EVPI.
    Finite posterior-sample error and conditional rollout error are both part
    of the finite estimator represented by this table.
    """
    cfg = config or T1Config(horizon=1)
    if table.rollout_means.ndim != 2 or table.rollout_means.shape[1] != 3:
        raise ValueError("rollout table must contain (models, 3) action means")
    estimated_qbar = table.rollout_means.mean(axis=0)
    exact_qbar = posterior_mean_action_values(cfg, counts)
    selected = int(np.argmax(estimated_qbar))
    regret = float(np.max(exact_qbar) - exact_qbar[selected])
    if regret < -1e-12:
        raise ArithmeticError("computational regret became negative; inspect Q/action indexing")
    return max(regret, 0.0)


def crr_diagnostics(computational_regret: float, evpi: float) -> CRRDiagnostics:
    """Apply the approved CRR edge convention without hiding raw EVPI noise.

    Finite-sample EVPI may be negative because it is a difference of Monte Carlo
    estimates, although population EVPI is non-negative. Preserve that raw value
    and clip only the operational EVPI used in CRR. Computational regret is
    structurally non-negative; a negative input is treated as an invalid result.
    The mathematically undefined 0/0 case maps to operational CRR=0 with an
    explicit ``zero_total_regret`` status.
    """
    if (isinstance(computational_regret, bool) or isinstance(evpi, bool) or
            not math.isfinite(computational_regret) or not math.isfinite(evpi)):
        raise ValueError("regret estimates must be finite real numbers")
    raw_rcomp = float(computational_regret)
    raw_evpi = float(evpi)
    if raw_rcomp < 0:
        raise ValueError("computational regret must be non-negative; inspect estimator output")
    operational_rcomp = raw_rcomp
    operational_evpi = max(0.0, raw_evpi)
    denominator = operational_rcomp + operational_evpi
    if denominator == 0.0:
        return CRRDiagnostics(raw_rcomp, raw_evpi, operational_rcomp,
                              operational_evpi, 0.0, "zero_total_regret")
    status = "negative_finite_sample_evpi_clipped" if raw_evpi < 0 else "defined"
    return CRRDiagnostics(raw_rcomp, raw_evpi, operational_rcomp,
                          operational_evpi, operational_rcomp / denominator, status)


def crr(computational_regret: float, evpi: float) -> float:
    """Return operational CRR under the approved edge-case convention.

    Use :func:`crr_diagnostics` when the raw EVPI estimate or status is needed.
    """
    return crr_diagnostics(computational_regret, evpi).crr
