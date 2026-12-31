"""P4 decomposition-aware THINK router for Arena-N.

The router estimates EVPI and finite-computation regret separately. Its
action-specific THINK index is a Monte-Carlo knowledge-gradient estimate:
expected improvement in the best posterior-predictive action value after
sampling one additional batch for a candidate action, divided by batch cost.
The route discounts this index by CRR, the estimated compute-reducible share.
"""
from __future__ import annotations
from dataclasses import dataclass
import math
import numpy as np
from triage.envs.arena_n import PAYOFF
from triage.models.dirichlet_model import DirichletOpponentModel
from aether.estimators import crr_diagnostics


@dataclass(frozen=True)
class Decomposition:
    evpi: float
    computational_regret: float
    crr: float
    posterior_mean_q: tuple[float, ...]
    finite_sample_action: int
    rollout_count: int
    raw_evpi: float = 0.0
    crr_status: str = "defined"


@dataclass(frozen=True)
class ThinkDecision:
    action: int
    route: str
    simulations: int
    batches: int
    evpi: float
    computational_regret: float
    crr: float
    think_index: float
    budget_exhausted: bool
    deadline_exhausted: bool
    reason: str
    raw_evpi: float = 0.0
    crr_status: str = "defined"


def _q(theta: np.ndarray) -> np.ndarray:
    return np.einsum("...ij,ij->...i", theta, np.asarray(PAYOFF, dtype=float))


def estimate_decomposition(model: DirichletOpponentModel, *, n_models: int = 2048,
                           rollout_count: int = 32, seed: int = 0,
                           legal_actions=tuple(range(6)),
                           n_rollout_replicates: int = 64) -> Decomposition:
    """Estimate EVPI and expected finite-rollout regret against Bayes action."""
    if n_models < 4 or rollout_count < 2 or n_rollout_replicates < 2:
        raise ValueError("n_models >= 4, rollout_count >= 2, replicates >= 2 required")
    legal = tuple(legal_actions)
    if not legal or any(a not in range(6) for a in legal):
        raise ValueError("legal_actions must be a non-empty subset of [0,5]")
    rng = np.random.default_rng(seed)
    theta = model.sample(n_models, rng)
    qtheta = _q(theta)
    payoff = np.asarray(PAYOFF, dtype=float)
    qbar = np.einsum("ij,ij->i", model.mean(), payoff)
    raw_evpi = float(np.max(qtheta[:, legal], axis=1).mean() - np.max(qbar[list(legal)]))
    p = model.mean()
    # Vectorised posterior-predictive rollout table. The estimator is unchanged:
    # each replicate samples `rollout_count` outcomes for every legal action,
    # chooses the rollout-greedy action, and records its regret against the
    # posterior-mean Bayes action. A seed still determines the complete result.
    legal_sorted = tuple(sorted(legal))
    probs = p[np.asarray(legal_sorted, dtype=int)]
    uniforms = rng.random((n_rollout_replicates, len(legal_sorted), rollout_count))
    cdf = np.cumsum(probs, axis=1)
    draws = np.sum(
        uniforms[..., None] >= cdf[None, :, None, :],
        axis=-1,
    )
    np.minimum(draws, 4, out=draws)
    action_ids = np.asarray(legal_sorted, dtype=int)
    sampled_rewards = payoff[action_ids[None, :, None], draws]
    estimates = sampled_rewards.mean(axis=2)
    chosen_actions = action_ids[np.argmax(estimates, axis=1)]
    best_bayes_value = float(np.max(qbar[list(legal_sorted)]))
    raw_regrets = best_bayes_value - qbar[chosen_actions]
    if np.any(raw_regrets < -1e-12):
        raise ArithmeticError("computational regret became negative; inspect legal-action/Q indexing")
    regrets = np.maximum(0.0, raw_regrets)  # remove only floating-point roundoff
    rcomp = float(np.mean(regrets))
    crr_info = crr_diagnostics(rcomp, raw_evpi)
    evpi = crr_info.operational_evpi
    ratio = crr_info.crr
    chosen_counts = np.bincount(chosen_actions, minlength=6)
    chosen_mode = int(np.argmax(chosen_counts))
    return Decomposition(evpi, rcomp, ratio, tuple(float(x) for x in qbar),
                         int(chosen_mode), int(rollout_count), raw_evpi, crr_info.status)


def _action_kg(model: DirichletOpponentModel, qhat: np.ndarray,
               counts: np.ndarray, action: int, legal: tuple[int, ...], *,
               batch_size: int, rng: np.random.Generator, mc_samples: int,
               posterior_mean: np.ndarray | None = None) -> float:
    """Expected best-value improvement from one batch, using scalar reductions.

    This is algebraically equivalent to constructing an ``mc_samples × 6``
    candidate-value matrix and taking its row-wise maximum, but avoids that
    temporary allocation and repeated posterior-mean calculation.
    """
    p = model.mean() if posterior_mean is None else posterior_mean
    payoff = np.asarray(PAYOFF, dtype=float)
    outcomes = rng.choice(5, size=(mc_samples, batch_size), p=p[action])
    batch_means = payoff[action, outcomes].mean(axis=1)
    old_n = int(counts[action])
    updated = ((old_n * qhat[action] + batch_size * batch_means) /
               (old_n + batch_size))
    other = tuple(a for a in legal if a != action)
    best_other = max((qhat[a] for a in other), default=-np.inf)
    old_best = max(qhat[a] for a in legal)
    expected_best = np.maximum(best_other, updated).mean()
    return max(0.0, float(expected_best - old_best))


def _action_kg_exact(model: DirichletOpponentModel, qhat: np.ndarray,
                     counts: np.ndarray, action: int, legal: tuple[int, ...], *,
                     batch_size: int) -> float:
    """Exact finite-outcome expectation for the current one-batch KG variant.

    Enumerates all ordered response sequences under the posterior-predictive
    categorical distribution. This is a validation/reference path for small
    batches; it does not claim a full Bayesian posterior-update KG.
    """
    from itertools import product
    if isinstance(batch_size, bool) or not isinstance(batch_size, int) or not 1 <= batch_size <= 6:
        raise ValueError("exact KG supports integer batch_size in [1, 6]")
    p = model.mean()[action]
    payoff = np.asarray(PAYOFF, dtype=float)
    old_n = int(counts[action])
    other = tuple(a for a in legal if a != action)
    best_other = max((qhat[a] for a in other), default=-np.inf)
    old_best = max(qhat[a] for a in legal)
    expected_best = 0.0
    for outcomes in product(range(5), repeat=batch_size):
        probability = float(np.prod(p[np.asarray(outcomes, dtype=int)]))
        if probability == 0.0:
            continue
        batch_mean = float(np.mean(payoff[action, np.asarray(outcomes, dtype=int)]))
        updated = (old_n * qhat[action] + batch_size * batch_mean) / (old_n + batch_size)
        expected_best += probability * max(best_other, updated)
    return max(0.0, float(expected_best - old_best))


def _best_kg_action(model: DirichletOpponentModel, qhat: np.ndarray,
                    counts: np.ndarray, legal: tuple[int, ...], *,
                    batch_size: int, seed: int, mc_samples: int,
                    estimator: str = "mc") -> tuple[int, float]:
    if estimator not in ("mc", "exact"):
        raise ValueError("estimator must be mc or exact")
    if estimator == "exact" and batch_size > 6:
        raise ValueError("exact KG supports batch_size <= 6")
    rng = np.random.default_rng(seed)
    posterior_mean = model.mean()
    if estimator == "exact":
        values = {a: _action_kg_exact(model, qhat, counts, a, legal, batch_size=batch_size)
                  for a in legal}
    else:
        values = {
            a: _action_kg(model, qhat, counts, a, legal, batch_size=batch_size,
                          rng=rng, mc_samples=mc_samples,
                          posterior_mean=posterior_mean)
            for a in legal
        }
    action = max(legal, key=lambda a: (values[a], -a))
    return int(action), float(values[action] / batch_size)


def think_index(model: DirichletOpponentModel, counts: dict[int, int], *,
                batch_size: int, seed: int = 0, legal_actions=tuple(range(6)),
                mc_samples: int = 256, q_estimates=None, estimator: str = "mc") -> float:
    """Return max action-specific KG per simulation, before CRR discount.

    ``q_estimates`` optionally supplies the current rollout-based action-value
    estimates. This is the allocator-facing continuation state: posterior
    parameters remain fixed during internal simulations, while accumulated
    Monte-Carlo estimates and sample counts evolve after each batch.
    """
    if isinstance(batch_size, bool) or not isinstance(batch_size, int) or batch_size < 1:
        raise ValueError("batch_size must be a positive integer")
    if isinstance(mc_samples, bool) or not isinstance(mc_samples, int) or mc_samples < 16:
        raise ValueError("mc_samples must be an integer >= 16")
    legal = tuple(legal_actions)
    if not legal or any(a not in range(6) for a in legal):
        raise ValueError("legal_actions must be a non-empty subset of [0,5]")
    qhat = np.einsum("ij,ij->i", model.mean(), np.asarray(PAYOFF, dtype=float))
    if q_estimates is not None:
        supplied = np.asarray(q_estimates, dtype=float)
        if supplied.shape != (6,) or not np.all(np.isfinite(supplied[list(legal)])):
            raise ValueError("q_estimates must be a finite length-6 vector on legal actions")
        qhat = supplied.copy()
    count_array = np.zeros(6, dtype=int)
    for a in legal:
        value = counts.get(a, 0)
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError("counts must be non-negative integers")
        count_array[a] = value
    _, index = _best_kg_action(model, qhat, count_array, legal,
                               batch_size=batch_size, seed=seed,
                               mc_samples=mc_samples, estimator=estimator)
    return index


def route_think(model: DirichletOpponentModel, *, legal_actions=tuple(range(6)),
                mode: str = "cost_penalised", lambda_c: float = 0.0,
                simulation_budget: int = 96, batch_size: int = 8,
                min_batches: int = 1, seed: int = 0, deadline: bool = True,
                n_models: int = 1024, force_full_budget: bool = False,
                kg_mc_samples: int = 128, kg_estimator: str = "mc",
                crr_discount_power: float = 1.0) -> ThinkDecision:
    """Run decomposition-aware THINK until VOC threshold or hard budget/deadline.

    In cost_penalised mode, CRR magnitude affects stopping through lambda_c.
    In budget_constrained mode, any positive CRR leaves the positive-index
    stopping test unchanged; CRR magnitude matters to P5 cross-agent ranking.
    """
    if mode not in ("cost_penalised", "budget_constrained"):
        raise ValueError("mode must be cost_penalised or budget_constrained")
    if (isinstance(simulation_budget, bool) or not isinstance(simulation_budget, int) or
            simulation_budget < 0 or isinstance(batch_size, bool) or
            not isinstance(batch_size, int) or batch_size < 1 or
            isinstance(min_batches, bool) or not isinstance(min_batches, int) or min_batches < 0):
        raise ValueError("budget, batch_size, and min_batches must be valid integers")
    if isinstance(lambda_c, bool) or not math.isfinite(lambda_c) or lambda_c < 0:
        raise ValueError("lambda_c must be finite and non-negative")
    if not isinstance(deadline, bool):
        raise ValueError("deadline must be boolean")
    if not isinstance(force_full_budget, bool):
        raise ValueError("force_full_budget must be boolean")
    if isinstance(kg_mc_samples, bool) or not isinstance(kg_mc_samples, int) or kg_mc_samples < 16:
        raise ValueError("kg_mc_samples must be an integer >= 16")
    if kg_estimator not in ("mc", "exact"):
        raise ValueError("kg_estimator must be mc or exact")
    if kg_estimator == "exact" and batch_size > 6:
        raise ValueError("exact KG supports batch_size <= 6")
    if isinstance(crr_discount_power, bool) or not math.isfinite(crr_discount_power) or crr_discount_power < 0:
        raise ValueError("crr_discount_power must be finite and non-negative")
    legal = tuple(int(a) for a in legal_actions)
    if not legal or any(a not in range(6) for a in legal):
        raise ValueError("legal_actions must be a non-empty subset of [0,5]")
    p = model.mean()
    payoff = np.asarray(PAYOFF, dtype=float)
    qhat = np.einsum("ij,ij->i", p, payoff)
    sums = np.zeros(6); counts = np.zeros(6, dtype=int)
    sims = 0; batches = 0
    max_batches = simulation_budget // batch_size
    if max_batches == 0:
        action = max(legal, key=lambda a: (qhat[a], -a))
        decomp = estimate_decomposition(model, n_models=n_models, rollout_count=2,
                                        seed=seed+991, legal_actions=legal)
        return ThinkDecision(int(action), "ACT", 0, 0, decomp.evpi,
                             decomp.computational_regret, decomp.crr, 0.0,
                             True, False, "hard_budget_below_minimum_batch",
                             decomp.raw_evpi, decomp.crr_status)
    required = min(min_batches, max_batches)
    last_index = 0.0
    stopped_by_deadline = False
    while batches < max_batches:
        if batches >= required:
            decomp_now = estimate_decomposition(
                model, n_models=max(256, min(n_models, 1024)),
                rollout_count=max(2, batches * batch_size),
                seed=seed + 1009 * (batches + 1), legal_actions=legal,
                n_rollout_replicates=32,
            )
            candidate, base_index = _best_kg_action(
                model, qhat, counts, legal, batch_size=batch_size,
                seed=seed + 7919 * (batches + 1), mc_samples=kg_mc_samples,
                estimator=kg_estimator,
            )
            discount = decomp_now.crr ** crr_discount_power if crr_discount_power > 0 else 1.0
            last_index = base_index * discount
            if mode == "cost_penalised" and last_index <= lambda_c:
                break
            if mode == "budget_constrained" and last_index <= 0 and not force_full_budget:
                break
        else:
            candidate, _ = _best_kg_action(
                model, qhat, counts, legal, batch_size=batch_size,
                seed=seed + 7919 * (batches + 1), mc_samples=kg_mc_samples,
                estimator=kg_estimator,
            )
        outcomes = np.random.default_rng(seed + 104729 * (batches + 1)).choice(
            5, size=batch_size, p=p[candidate]
        )
        rewards = payoff[candidate, outcomes]
        sums[candidate] += float(rewards.sum())
        counts[candidate] += batch_size
        qhat[candidate] = sums[candidate] / counts[candidate]
        sims += batch_size
        batches += 1
        if not deadline:
            stopped_by_deadline = True
            break
    action = max(legal, key=lambda a: (qhat[a], -a))
    decomp = estimate_decomposition(
        model, n_models=n_models, rollout_count=max(2, batches * batch_size),
        seed=seed+991, legal_actions=legal,
    )
    budget_exhausted = simulation_budget - sims < batch_size
    if batches == 0:
        reason = "hard_budget_below_minimum_batch"
    elif stopped_by_deadline:
        reason = "deadline_forced_stop"
    elif sims >= simulation_budget or batches >= max_batches:
        reason = "hard_budget_limit"
    else:
        reason = "THINK_index_below_threshold"
    return ThinkDecision(int(action), "ACT", sims, batches, decomp.evpi,
                         decomp.computational_regret, decomp.crr, last_index,
                         budget_exhausted, stopped_by_deadline, reason,
                         decomp.raw_evpi, decomp.crr_status)


def best_think_batch_action(model: DirichletOpponentModel, q_estimates, counts: dict[int, int], *,
                            batch_size: int, seed: int = 0,
                            legal_actions=tuple(range(6)), mc_samples: int = 256,
                            estimator: str = "mc") -> tuple[int, float]:
    """Public P4 API: choose the action for the next THINK batch and return raw KG/sim.

    Kept separate from route_think so a global allocator can arbitrate across
    agents without invoking independent per-agent stopping loops.
    """
    legal = tuple(int(a) for a in legal_actions)
    if not legal or any(a not in range(6) for a in legal):
        raise ValueError("legal_actions must be a non-empty subset of [0,5]")
    qhat = np.asarray(q_estimates, dtype=float)
    if qhat.shape != (6,) or not np.all(np.isfinite(qhat[list(legal)])):
        raise ValueError("q_estimates must be a finite length-6 vector on legal actions")
    count_array = np.zeros(6, dtype=int)
    for action in legal:
        value = counts.get(action, 0)
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError("counts must be non-negative integers")
        count_array[action] = value
    return _best_kg_action(
        model, qhat, count_array, legal, batch_size=batch_size,
        seed=seed, mc_samples=mc_samples, estimator=estimator,
    )
