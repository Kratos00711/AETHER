"""Candidate AETHER adapter for the BMPS Beta-Bernoulli metalevel task.

This is an explicitly bounded one-step EVPI-reduction operationalization. It
uses only public Beta posterior parameters, expected Bernoulli outcomes, and
the declared computation cost. It is NOT represented as a full reproduction
of every AETHER THINK-PROBE-ACT component or as a canonical BMPS comparator.
Independent semantic review is required before confirmatory use.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
import numpy as np

from .policy import MetaActionValue, choose_meta_action
from .bmps import _validate_multi_state, _validate_cost_horizon, _validate_remaining


@dataclass(frozen=True)
class AetherBMPSDecision:
    action: int | None
    component: str | None
    expected_evpi_reduction: float | None
    rate: float | None
    diagnostics: dict


def _evpi_from_draws(draws: np.ndarray, means: np.ndarray) -> float:
    """Monte Carlo EVPI = E[max theta] - max E[theta]."""
    return float(np.mean(np.max(draws, axis=1)) - np.max(means))


def _posterior_evpi(alpha: np.ndarray, beta: np.ndarray, *, samples: int,
                    rng: np.random.Generator) -> float:
    means = alpha / (alpha + beta)
    draws = rng.beta(alpha, beta, size=(samples, len(alpha)))
    return _evpi_from_draws(draws, means)


def choose_aether_bmps_action(
    alpha,
    beta,
    cost: float,
    remaining: int,
    *,
    mc_samples: int = 8192,
    seed: int = 0,
) -> AetherBMPSDecision:
    """Choose a computation by expected one-step EVPI reduction per cost.

    For each arm, integrate over its posterior-predictive Bernoulli outcome.
    Estimate the current and post-observation EVPI with independent,
    domain-separated Monte Carlo streams. Select the largest positive
    reduction/cost ratio, requiring ratio > 1 (reduction exceeds cost).
    STOP is returned when no positive-net action exists or no computations
    remain.

    No latent arm mean, future observation, or evaluator-only value is read.
    """
    a, b = _validate_multi_state(alpha, beta, integer_counts=False)
    remaining = _validate_remaining(remaining)
    cost, _ = _validate_cost_horizon(cost, max(1, remaining + 1))
    if cost <= 0:
        raise ValueError("candidate adapter requires strictly positive computation cost")
    if not isinstance(mc_samples, (int, np.integer)) or isinstance(mc_samples, (bool, np.bool_)) or mc_samples < 128:
        raise ValueError("mc_samples must be an integer >= 128")
    if not isinstance(seed, (int, np.integer)) or isinstance(seed, (bool, np.bool_)) or seed < 0:
        raise ValueError("seed must be a non-negative integer")
    if remaining == 0:
        return AetherBMPSDecision(None, None, None, None, {
            "reason": "computation_horizon_exhausted", "mc_samples": int(mc_samples),
            "seed": int(seed), "policy_information": "alpha,beta,cost,remaining"
        })

    # Separate deterministic streams for current EVPI and each arm/outcome.
    children = np.random.SeedSequence(int(seed)).spawn(1 + 2 * len(a))
    current_rng = np.random.default_rng(children[0])
    current_evpi = _posterior_evpi(a, b, samples=int(mc_samples), rng=current_rng)
    actions = []
    per_arm = []
    for i in range(len(a)):
        p_success = float(a[i] / (a[i] + b[i]))
        a1, b1 = a.copy(), b.copy()
        a0, b0 = a.copy(), b.copy()
        a1[i] += 1.0
        b0[i] += 1.0
        rng1 = np.random.default_rng(children[1 + 2 * i])
        rng0 = np.random.default_rng(children[2 + 2 * i])
        evpi_success = _posterior_evpi(a1, b1, samples=int(mc_samples), rng=rng1)
        evpi_failure = _posterior_evpi(a0, b0, samples=int(mc_samples), rng=rng0)
        expected_after = p_success * evpi_success + (1.0 - p_success) * evpi_failure
        reduction = current_evpi - expected_after
        action = MetaActionValue(
            name=f"COMPUTE_ARM_{i}", component="evpi",
            expected_reduction=float(reduction), cost=float(cost)
        )
        actions.append(action)
        per_arm.append({
            "arm": i, "predictive_success_probability": p_success,
            "evpi_after_success": evpi_success,
            "evpi_after_failure": evpi_failure,
            "expected_evpi_after": expected_after,
            "estimated_evpi_reduction": float(reduction),
            "reduction_per_cost": float(reduction / cost) if cost > 0 else None,
        })

    selected_name, selected = choose_meta_action(actions, cost_price=1.0)
    action_index = None if selected is None else int(selected.name.rsplit("_", 1)[1])
    return AetherBMPSDecision(
        action=action_index,
        component=None if selected is None else selected.component,
        expected_evpi_reduction=None if selected is None else float(selected.expected_reduction),
        rate=None if selected is None else float(selected.rate),
        diagnostics={
            "adapter": "aether_one_step_evpi_reduction_candidate_v919",
            "classification": "development_candidate_not_semantically_approved",
            "current_evpi_estimate": current_evpi,
            "per_arm": per_arm,
            "cost": float(cost), "remaining": int(remaining),
            "mc_samples": int(mc_samples), "seed": int(seed),
            "selection_rule": "argmax expected EVPI reduction / cost; select only if ratio > 1",
            "policy_information": "public Beta posterior alpha/beta, cost, remaining horizon",
            "latent_information_access": False,
        },
    )
