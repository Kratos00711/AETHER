"""P6 PROBE rule for T1 using posterior reweighting and an ESS fallback.

The implementation follows TRIAGE master-plan §4.4.  The conditional action
values are exact one-step Q_a(theta) values under T1; future reuse is represented
by the explicit H_eff supplied by the caller.  This is a myopic heuristic, not
an exact Bayes-optimal probing policy.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import numpy as np

from aether.envs.t1_repeated_game import T1Config
from aether.estimators.uncertainty import (
    conditional_action_values,
    posterior_parameters,
)


@dataclass(frozen=True)
class ProbeActionValue:
    action: int
    immediate_cost: float
    expected_evpi_after: float
    evpi_reduction_raw: float
    evpi_reduction: float
    h_eff: float
    probe_value: float
    ess_by_response: tuple[float, ...]
    fallback_resamples: int


@dataclass(frozen=True)
class ProbeDecision:
    action: int
    route: str
    current_evpi_raw: float
    current_evpi: float
    posterior_mean_q: tuple[float, ...]
    probe_values: tuple[ProbeActionValue, ...]
    reason: str


def _validate_counts(counts: Iterable[int]) -> tuple[int, ...]:
    raw = tuple(counts)
    if len(raw) != 9 or any(isinstance(x, (bool, np.bool_)) or
                            not isinstance(x, (int, np.integer)) or x < 0 for x in raw):
        raise ValueError("counts must contain nine non-negative integers")
    return tuple(int(x) for x in raw)


def _evpi(q: np.ndarray) -> float:
    return float(np.mean(np.max(q, axis=1)) - np.max(np.mean(q, axis=0)))


def probe_decision(
    config: T1Config,
    counts: Iterable[int] = (0,) * 9,
    *,
    remaining_decisions: int,
    context_frequencies: Iterable[float] = (1 / 3, 1 / 3, 1 / 3),
    h_eff_scale: float = 1.0,
    n_models: int = 2048,
    seed: int = 0,
    min_ess_fraction: float = 0.25,
) -> ProbeDecision:
    """Choose PROBE or ACT using expected posterior-EVPI reduction.

    ``remaining_decisions`` counts decisions *after* the current action, because
    information from a probe is only reusable after its response is observed.

    For probe action p and response b, importance weights are proportional to
    theta[p,b]. If ESS < M/4 (configurable only to make fallback tests easy),
    the posterior is sampled afresh from the conjugate Dirichlet update.
    """
    if isinstance(remaining_decisions, bool) or not isinstance(remaining_decisions, int) or remaining_decisions < 0:
        raise ValueError("remaining_decisions must be a non-negative integer")
    if isinstance(n_models, bool) or not isinstance(n_models, int) or n_models < 16:
        raise ValueError("n_models must be an integer >= 16")
    if not np.isfinite(h_eff_scale) or h_eff_scale < 0:
        raise ValueError("h_eff_scale must be finite and non-negative")
    if not np.isfinite(min_ess_fraction) or not 0 < min_ess_fraction <= 1:
        raise ValueError("min_ess_fraction must be in (0, 1]")
    freq = np.asarray(tuple(context_frequencies), dtype=float)
    if freq.shape != (3,) or np.any(~np.isfinite(freq)) or np.any(freq < 0) or not np.isclose(freq.sum(), 1.0):
        raise ValueError("context_frequencies must be a length-3 probability vector")

    state_counts = _validate_counts(counts)
    if sum(state_counts) + 1 + remaining_decisions > config.horizon:
        raise ValueError("observed counts + current decision + future decisions exceed T1 horizon")
    rng = np.random.default_rng(seed)
    alpha = posterior_parameters(config, state_counts)
    theta = np.stack([rng.dirichlet(alpha[a], size=n_models) for a in range(3)], axis=1)
    q_samples = conditional_action_values(theta, config)
    qbar = conditional_action_values(alpha / alpha.sum(axis=1, keepdims=True), config)
    current_evpi_raw = _evpi(q_samples)
    current_evpi = max(0.0, current_evpi_raw)
    best_value = float(np.max(qbar))

    action_values: list[ProbeActionValue] = []
    for action in range(3):
        predictive = alpha[action] / alpha[action].sum()
        expected_post_evpi = 0.0
        ess_values: list[float] = []
        fallback_count = 0
        for response, response_probability in enumerate(predictive):
            if response_probability <= 0:
                continue
            raw_weights = theta[:, action, response]
            weight_sum = float(raw_weights.sum())
            if weight_sum <= np.finfo(float).tiny:
                ess = 0.0
                weights = None
            else:
                weights = raw_weights / weight_sum
                ess = float(1.0 / np.sum(weights * weights))
            ess_values.append(ess)

            if weights is None or ess < min_ess_fraction * n_models:
                updated_alpha = alpha.copy()
                updated_alpha[action, response] += 1.0
                refreshed = np.stack([
                    rng.dirichlet(updated_alpha[a], size=n_models) for a in range(3)
                ], axis=1)
                post_q = conditional_action_values(refreshed, config)
                post_evpi = max(0.0, _evpi(post_q))
                fallback_count += 1
            else:
                post_q_mean = np.sum(weights[:, None] * q_samples, axis=0)
                post_evpi_raw = float(np.sum(weights * np.max(q_samples, axis=1)) - np.max(post_q_mean))
                post_evpi = max(0.0, post_evpi_raw)
            expected_post_evpi += float(response_probability) * post_evpi

        raw_reduction = current_evpi - expected_post_evpi
        operational_reduction = max(0.0, raw_reduction)
        # Master-plan convention: future context reuse cannot exceed the
        # remaining number of decisions, even in scale sensitivity runs.
        h_eff = float(min(remaining_decisions, remaining_decisions * freq[action] * h_eff_scale))
        immediate_cost = max(0.0, best_value - float(qbar[action]))
        value = h_eff * operational_reduction - immediate_cost
        action_values.append(ProbeActionValue(
            action=action,
            immediate_cost=immediate_cost,
            expected_evpi_after=float(expected_post_evpi),
            evpi_reduction_raw=float(raw_reduction),
            evpi_reduction=float(operational_reduction),
            h_eff=h_eff,
            probe_value=float(value),
            ess_by_response=tuple(ess_values),
            fallback_resamples=fallback_count,
        ))

    best_probe = max(action_values, key=lambda item: (item.probe_value, -item.action))
    if best_probe.probe_value > 0.0:
        return ProbeDecision(best_probe.action, "PROBE", current_evpi_raw, current_evpi,
                             tuple(float(x) for x in qbar), tuple(action_values),
                             "positive_reuse_weighted_evpi_reduction")
    act = int(np.argmax(qbar))
    return ProbeDecision(act, "ACT", current_evpi_raw, current_evpi,
                         tuple(float(x) for x in qbar), tuple(action_values),
                         "no_probe_has_positive_net_value")
