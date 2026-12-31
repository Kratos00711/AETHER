"""Arena-N PROBE routing over its native 6-context/5-response posterior.

This is deliberately separate from the T1 3x3 probe implementation.  The
Arena-N action index selects the context whose response is observed; future
context reuse is supplied explicitly by the caller.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Iterable

import numpy as np

from triage.envs.arena_n import PAYOFF
from triage.models.dirichlet_model import DirichletOpponentModel


@dataclass(frozen=True)
class ArenaProbeActionValue:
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
class ArenaProbeDecision:
    action: int
    route: str
    current_evpi_raw: float
    current_evpi: float
    posterior_mean_q: tuple[float, ...]
    probe_values: tuple[ArenaProbeActionValue, ...]
    reason: str
    posterior_model_draws: int
    fallback_resamples: int


def _evpi(q: np.ndarray) -> float:
    return float(np.mean(np.max(q, axis=1)) - np.max(np.mean(q, axis=0)))


def probe_arena_n(
    model: DirichletOpponentModel,
    *,
    legal_actions: Iterable[int] = tuple(range(6)),
    remaining_reuse_decisions: int,
    context_frequencies: Iterable[float] = (1 / 6,) * 6,
    h_eff_scale: float = 1.0,
    n_models: int = 1024,
    seed: int = 0,
    min_ess_fraction: float = 0.25,
) -> ArenaProbeDecision:
    """Choose a context/action to probe or ACT under Arena-N's own posterior.

    ``remaining_reuse_decisions`` counts decisions after the selected action.
    The immediate cost is posterior-mean opportunity cost relative to the best
    currently legal action.  The information term is posterior EVPI reduction.
    """
    legal = tuple(legal_actions)
    if not legal or len(set(legal)) != len(legal) or any(
        isinstance(a, (bool, np.bool_)) or not isinstance(a, (int, np.integer)) or a not in range(6)
        for a in legal
    ):
        raise ValueError("legal_actions must be unique action indices in [0,5]")
    if (isinstance(remaining_reuse_decisions, bool) or
            not isinstance(remaining_reuse_decisions, int) or remaining_reuse_decisions < 0):
        raise ValueError("remaining_reuse_decisions must be a non-negative integer")
    if isinstance(n_models, bool) or not isinstance(n_models, int) or n_models < 16:
        raise ValueError("n_models must be an integer >= 16")
    if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
        raise ValueError("seed must be a non-negative integer")
    if not math.isfinite(h_eff_scale) or h_eff_scale < 0:
        raise ValueError("h_eff_scale must be finite and non-negative")
    if not math.isfinite(min_ess_fraction) or not 0 < min_ess_fraction <= 1:
        raise ValueError("min_ess_fraction must be in (0,1]")
    freq = np.asarray(tuple(context_frequencies), dtype=float)
    if (freq.shape != (6,) or np.any(~np.isfinite(freq)) or np.any(freq < 0)
            or not np.isclose(freq.sum(), 1.0)):
        raise ValueError("context_frequencies must be a length-6 probability vector")

    rng = np.random.default_rng(seed)
    alpha = model.parameters()
    theta = model.sample(n_models, rng)
    payoff = np.asarray(PAYOFF, dtype=float)
    q_samples = np.einsum("mij,ij->mi", theta, payoff)
    qbar = np.einsum("ij,ij->i", model.mean(), payoff)
    current_evpi_raw = _evpi(q_samples[:, legal])
    current_evpi = max(0.0, current_evpi_raw)
    best_value = float(np.max(qbar[list(legal)]))

    values: list[ArenaProbeActionValue] = []
    for action in legal:
        predictive = alpha[action] / alpha[action].sum()
        expected_post_evpi = 0.0
        ess_values: list[float] = []
        fallbacks = 0
        for response, probability in enumerate(predictive):
            weights_raw = theta[:, action, response]
            weight_sum = float(weights_raw.sum())
            if weight_sum <= np.finfo(float).tiny:
                ess = 0.0
                weights = None
            else:
                weights = weights_raw / weight_sum
                ess = float(1.0 / np.sum(weights * weights))
            ess_values.append(ess)
            if weights is None or ess < min_ess_fraction * n_models:
                updated = alpha.copy()
                updated[action, response] += 1.0
                refreshed = np.stack(
                    [rng.dirichlet(updated[row], size=n_models) for row in range(6)], axis=1
                )
                refreshed_q = np.einsum("mij,ij->mi", refreshed, payoff)
                post_evpi = max(0.0, _evpi(refreshed_q[:, legal]))
                fallbacks += 1
            else:
                weighted_q = np.sum(weights[:, None] * q_samples, axis=0)
                post_raw = float(np.sum(weights * np.max(q_samples[:, legal], axis=1))
                                 - np.max(weighted_q[list(legal)]))
                post_evpi = max(0.0, post_raw)
            expected_post_evpi += float(probability) * post_evpi

        raw_reduction = current_evpi - expected_post_evpi
        reduction = max(0.0, raw_reduction)
        h_eff = float(min(remaining_reuse_decisions,
                          remaining_reuse_decisions * freq[action] * h_eff_scale))
        immediate_cost = max(0.0, best_value - float(qbar[action]))
        probe_value = h_eff * reduction - immediate_cost
        values.append(ArenaProbeActionValue(
            action=int(action), immediate_cost=immediate_cost,
            expected_evpi_after=float(expected_post_evpi),
            evpi_reduction_raw=float(raw_reduction), evpi_reduction=float(reduction),
            h_eff=h_eff, probe_value=float(probe_value),
            ess_by_response=tuple(ess_values), fallback_resamples=fallbacks,
        ))

    best_probe = max(values, key=lambda item: (item.probe_value, -item.action))
    if best_probe.probe_value > 0:
        total_fallbacks = sum(item.fallback_resamples for item in values)
        return ArenaProbeDecision(best_probe.action, "PROBE", current_evpi_raw,
                                  current_evpi, tuple(map(float, qbar)), tuple(values),
                                  "positive_reuse_weighted_evpi_reduction",
                                  6 * n_models * (1 + total_fallbacks), total_fallbacks)
    best_act = max(legal, key=lambda a: (qbar[a], -a))
    total_fallbacks = sum(item.fallback_resamples for item in values)
    return ArenaProbeDecision(int(best_act), "ACT", current_evpi_raw, current_evpi,
                              tuple(map(float, qbar)), tuple(values),
                              "no_probe_has_positive_net_value",
                              6 * n_models * (1 + total_fallbacks), total_fallbacks)
