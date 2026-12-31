"""P5 shared-budget allocator for AETHER's TRIAGE decision framework.

The allocator consumes the P4 THINK index. When P6 is enabled, served agents
can additionally route through the native Arena-N PROBE planner; this remains
opt-in so historical P5 experiments retain their original behavior.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import heapq
import math
from typing import Iterable, Sequence

import numpy as np

from triage.envs.arena_n import PAYOFF
from triage.models.dirichlet_model import DirichletOpponentModel
from triage.planners.triage_policy import (
    best_think_batch_action, estimate_decomposition, route_think,
)
from triage.planners.arena_probe import probe_arena_n


def _make_seed_streams(requests: Sequence["AgentRequest"], seed: int):
    """Create independent scheduler/agent streams via SeedSequence.spawn."""
    if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
        raise ValueError("seed must be a non-negative integer")
    max_id = max(r.agent_id for r in requests)
    children = np.random.SeedSequence(seed).spawn(max_id + 2)

    def seed_value(sequence: np.random.SeedSequence) -> int:
        words = sequence.generate_state(2, dtype=np.uint32)
        return int(words[0]) | (int(words[1]) << 32)

    scheduler_seed = seed_value(children[0])
    agent_sequences = children[1:]

    def next_agent_seed(agent_id: int) -> int:
        return seed_value(agent_sequences[agent_id].spawn(1)[0])

    return scheduler_seed, next_agent_seed


@dataclass(frozen=True)
class AgentRequest:
    agent_id: int
    model: DirichletOpponentModel
    legal_actions: tuple[int, ...]
    urgency: float = 0.0
    deadline: int | None = None
    cached_action: int | None = None
    tick: int = 0
    probe_context_frequencies: tuple[float, ...] | None = None
    service_age: int = 0

    def __post_init__(self) -> None:
        if isinstance(self.agent_id, bool) or not isinstance(self.agent_id, int) or self.agent_id < 0:
            raise ValueError("agent_id must be a non-negative integer")
        legal = tuple(self.legal_actions)
        if not legal or len(set(legal)) != len(legal) or any(
            isinstance(a, bool) or not isinstance(a, int) or a not in range(6) for a in legal
        ):
            raise ValueError("legal_actions must be unique action indices in [0,5]")
        if isinstance(self.urgency, bool) or not math.isfinite(float(self.urgency)):
            raise ValueError("urgency must be finite")
        if self.deadline is not None and (
            isinstance(self.deadline, bool) or not isinstance(self.deadline, int)
        ):
            raise ValueError("deadline must be an integer or None")
        if self.cached_action is not None and (
            isinstance(self.cached_action, bool) or self.cached_action not in range(6)
        ):
            raise ValueError("cached_action must be an action index in [0,5]")
        if isinstance(self.tick, bool) or not isinstance(self.tick, int) or self.tick < 0:
            raise ValueError("tick must be a non-negative integer")
        if isinstance(self.service_age, bool) or not isinstance(self.service_age, int) or self.service_age < 0:
            raise ValueError("service_age must be a non-negative integer")
        if self.probe_context_frequencies is not None:
            freq = np.asarray(self.probe_context_frequencies, dtype=float)
            if (freq.shape != (6,) or np.any(~np.isfinite(freq)) or np.any(freq < 0)
                    or not np.isclose(freq.sum(), 1.0)):
                raise ValueError("probe_context_frequencies must be a length-6 probability vector")


@dataclass
class _AgentWork:
    request: AgentRequest
    q: np.ndarray
    counts: np.ndarray = field(default_factory=lambda: np.zeros(6, dtype=np.int64))
    sums: np.ndarray = field(default_factory=lambda: np.zeros(6, dtype=np.float64))
    crr: float = 0.0
    evpi: float = 0.0
    computational_regret: float = 0.0
    raw_evpi: float = 0.0
    crr_status: str = "not_computed"
    next_action: int = 0
    index: float = 0.0
    index_action: int = 0
    raw_index: float = 0.0
    batches: int = 0
    simulations: int = 0
    fallback: str = "none"


@dataclass(frozen=True)
class AgentAllocation:
    agent_id: int
    action: int
    route: str
    simulations: int
    batches: int
    raw_think_index: float
    think_index: float
    evpi: float
    computational_regret: float
    crr: float
    deadline_miss: bool
    fallback: str
    urgency: float
    deadline: int | None
    q_estimates: tuple[float, ...]
    reason: str = "ACT"
    raw_evpi: float | None = None
    crr_status: str = "not_computed"
    probe_value: float | None = None
    probe_current_evpi: float | None = None
    probe_evpi_reduction: float | None = None
    probe_h_eff: float | None = None
    probe_min_ess: float | None = None
    probe_posterior_model_draws: int | None = None
    probe_fallback_resamples: int | None = None
    service_age: int = 0


@dataclass(frozen=True)
class AllocationResult:
    policy: str
    tick_budget: int
    spent: int
    unused: int
    batch_size: int
    allocations: tuple[AgentAllocation, ...]
    heap_pops: int

    @property
    def total_batches(self) -> int:
        return sum(a.batches for a in self.allocations)

    @property
    def service_order(self) -> tuple[int, ...]:
        """Agent IDs in the scheduler order used for minimum-batch service."""
        def key(a: AgentAllocation):
            deadline = a.deadline if a.deadline is not None else math.inf
            return (-float(a.urgency), deadline, -a.service_age, a.agent_id)
        return tuple(a.agent_id for a in sorted(self.allocations, key=key))

    @property
    def deadline_misses(self) -> int:
        return sum(a.deadline_miss for a in self.allocations)


def _validate_common(requests: Sequence[AgentRequest], tick_budget: int,
                     batch_size: int, min_batches: int) -> None:
    if not requests:
        raise ValueError("at least one agent request is required")
    ids = [r.agent_id for r in requests]
    if len(set(ids)) != len(ids):
        raise ValueError("agent_id values must be unique")
    for name, value, minimum in (
        ("tick_budget", tick_budget, 0), ("batch_size", batch_size, 1),
        ("min_batches", min_batches, 1),
    ):
        if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
            raise ValueError(f"{name} must be an integer >= {minimum}")


def _priority_key(request: AgentRequest):
    # Higher urgency and earlier deadlines retain priority. Among equal-priority
    # requests, serve the agent that has waited longest before using stable ID.
    deadline = request.deadline if request.deadline is not None else math.inf
    return (-float(request.urgency), deadline, -request.service_age, request.agent_id)


def _fallback_action(request: AgentRequest) -> tuple[int, str]:
    legal = request.legal_actions
    if request.cached_action is not None and request.cached_action in legal:
        return int(request.cached_action), "cached_plan"
    q = np.einsum("ij,ij->i", request.model.mean(), np.asarray(PAYOFF, dtype=float))
    return int(max(legal, key=lambda a: (q[a], -a))), "greedy_posterior"


def _refresh_decomposition(work: _AgentWork, *, seed: int,
                            n_models: int) -> None:
    """Refresh P4 EVPI/R_comp/CRR at the current per-agent rollout count.

    P4's local THINK router recomputes the decomposition as batches accumulate.
    The global allocator must do the same; freezing CRR for an entire tick would
    make its cross-agent priorities inconsistent with the P4 index definition.
    """
    decomp = estimate_decomposition(
        work.request.model,
        n_models=max(256, min(n_models, 1024)),
        rollout_count=max(2, work.simulations),
        seed=seed,
        legal_actions=work.request.legal_actions,
        n_rollout_replicates=32,
    )
    work.crr = decomp.crr
    work.evpi = decomp.evpi
    work.raw_evpi = decomp.raw_evpi
    work.crr_status = decomp.crr_status
    work.computational_regret = decomp.computational_regret


def _new_work(request: AgentRequest, *, seed: int, batch_size: int,
              n_models: int) -> _AgentWork:
    q = np.einsum("ij,ij->i", request.model.mean(), np.asarray(PAYOFF, dtype=float))
    work = _AgentWork(request=request, q=q)
    # Initial diagnostic for the rare case where the request cannot receive its
    # minimum batch. Served agents refresh this at their actual rollout count.
    _refresh_decomposition(
        work, seed=seed, n_models=n_models,
    )
    return work


def _run_batch(work: _AgentWork, action: int, batch_size: int, seed: int) -> None:
    rng = np.random.default_rng(seed)
    p = work.request.model.mean()
    outcomes = rng.choice(5, size=batch_size, p=p[action])
    rewards = np.asarray(PAYOFF, dtype=float)[action, outcomes]
    work.sums[action] += float(rewards.sum())
    work.counts[action] += batch_size
    work.q[action] = work.sums[action] / work.counts[action]
    work.batches += 1
    work.simulations += batch_size


def _index(work: _AgentWork, *, batch_size: int, seed: int,
           mc_samples: int, kg_estimator: str = "mc") -> tuple[int, float, float]:
    counts = {a: int(work.counts[a]) for a in work.request.legal_actions}
    action, raw = best_think_batch_action(
        work.request.model, work.q, counts, batch_size=batch_size,
        seed=seed, legal_actions=work.request.legal_actions,
        mc_samples=mc_samples, estimator=kg_estimator,
    )
    return action, raw, raw * work.crr


def allocate_global(
    requests: Sequence[AgentRequest], tick_budget: int, *,
    batch_size: int = 8, min_batches: int = 1,
    mode: str = "budget_constrained", lambda_c: float = 0.0,
    seed: int = 0, n_models: int = 256, mc_samples: int = 128,
    kg_estimator: str = "mc", probe_enabled: bool = False,
    probe_remaining_reuse_decisions: int = 0,
    probe_context_frequencies: Sequence[float] = (1/6,)*6,
    probe_h_eff_scale: float = 1.0, probe_n_models: int = 1024,
) -> AllocationResult:
    """Allocate THINK compute, then optionally route through Arena-N PROBE/ACT.

    Every agent first receives ``min_batches`` in urgency/deadline order while
    budget permits. Unserved agents get cached-plan or posterior-greedy
    fallback and an explicit deadline-miss record. Remaining batches are
    dispatched by a max-heap, with each selected agent's index recomputed
    after the batch.
    """
    _validate_common(requests, tick_budget, batch_size, min_batches)
    if mode not in ("cost_penalised", "budget_constrained"):
        raise ValueError("mode must be cost_penalised or budget_constrained")
    if isinstance(lambda_c, bool) or not math.isfinite(lambda_c) or lambda_c < 0:
        raise ValueError("lambda_c must be finite and non-negative")
    if isinstance(n_models, bool) or not isinstance(n_models, int) or n_models < 4:
        raise ValueError("n_models must be an integer >= 4")
    if isinstance(mc_samples, bool) or not isinstance(mc_samples, int) or mc_samples < 16:
        raise ValueError("mc_samples must be an integer >= 16")
    if kg_estimator not in ("mc", "exact") or (kg_estimator == "exact" and batch_size > 6):
        raise ValueError("kg_estimator must be mc, or exact with batch_size <= 6")
    if not isinstance(probe_enabled, bool):
        raise ValueError("probe_enabled must be boolean")
    if (isinstance(probe_remaining_reuse_decisions, bool) or
            not isinstance(probe_remaining_reuse_decisions, int) or probe_remaining_reuse_decisions < 0):
        raise ValueError("probe_remaining_reuse_decisions must be a non-negative integer")
    if isinstance(probe_n_models, bool) or not isinstance(probe_n_models, int) or probe_n_models < 16:
        raise ValueError("probe_n_models must be an integer >= 16")
    if not math.isfinite(probe_h_eff_scale) or probe_h_eff_scale < 0:
        raise ValueError("probe_h_eff_scale must be finite and non-negative")

    ordered = sorted(requests, key=_priority_key)
    _, next_agent_seed = _make_seed_streams(ordered, seed)
    works = {
        req.agent_id: _new_work(
            req, seed=next_agent_seed(req.agent_id),
            batch_size=batch_size, n_models=n_models,
        )
        for req in ordered
    }
    remaining = tick_budget
    min_cost = batch_size * min_batches
    # Stage 1: minimum service in urgency/deadline order.
    for req in ordered:
        work = works[req.agent_id]
        if remaining < min_cost:
            action, fallback = _fallback_action(req)
            work.next_action, work.fallback = action, fallback
            continue
        for j in range(min_batches):
            action, _, _ = _index(
                work, batch_size=batch_size,
                seed=next_agent_seed(req.agent_id),
                mc_samples=mc_samples, kg_estimator=kg_estimator,
            )
            _run_batch(work, action, batch_size,
                       next_agent_seed(req.agent_id))
            remaining -= batch_size
        _refresh_decomposition(
            work,
            seed=next_agent_seed(req.agent_id),
            n_models=n_models,
        )
        work.next_action, work.raw_index, work.index = _index(
            work, batch_size=batch_size,
            seed=next_agent_seed(req.agent_id),
            mc_samples=mc_samples, kg_estimator=kg_estimator,
        )
        work.index_action = work.next_action

    # Stage 2: global max-heap. Stable tie-breaking preserves urgency/deadline.
    heap = []
    generation = {req.agent_id: 0 for req in ordered}
    for req in ordered:
        work = works[req.agent_id]
        if work.batches < min_batches:
            continue
        # Budget-constrained mode spends every available full batch. A zero
        # estimated KG is not a reason to leave a hard simulation budget unused;
        # it only determines tie-breaking. Cost-penalised mode may stop at λ_c.
        eligible = (mode == "budget_constrained" or work.index > lambda_c)
        if eligible and remaining >= batch_size:
            heapq.heappush(heap, (-work.index, *_priority_key(req),
                                  generation[req.agent_id], req.agent_id))
    heap_pops = 0
    while remaining >= batch_size and heap:
        neg_index, _, _, _, _, gen, agent_id = heapq.heappop(heap)
        if gen != generation[agent_id]:
            continue
        heap_pops += 1
        work = works[agent_id]
        # The index action was computed when this work item entered the heap.
        # Its Q estimates/counts have not changed while it waited, so reuse it
        # rather than evaluating the same KG problem a second time.
        action = work.index_action
        _run_batch(work, action, batch_size,
                   next_agent_seed(agent_id))
        remaining -= batch_size
        work.next_action = action
        _refresh_decomposition(
            work,
            seed=next_agent_seed(agent_id),
            n_models=n_models,
        )
        work.index_action, work.raw_index, work.index = _index(
            work, batch_size=batch_size,
            seed=next_agent_seed(agent_id),
            mc_samples=mc_samples, kg_estimator=kg_estimator,
        )
        generation[agent_id] += 1
        eligible = (mode == "budget_constrained" or work.index > lambda_c)
        if eligible:
            heapq.heappush(heap, (-work.index, *_priority_key(work.request),
                                  generation[agent_id], agent_id))

    # Stage 3: optional P6 PROBE on the native Arena-N posterior.
    output = []
    for req in sorted(requests, key=lambda r: r.agent_id):
        work = works[req.agent_id]
        if work.batches:
            action = max(req.legal_actions, key=lambda a: (work.q[a], -a))
            fallback = "none"
            deadline_miss = False
            threshold = lambda_c if mode == "cost_penalised" else 0.0
            reason = ("tick_budget_exhausted" if remaining < batch_size else
                      "THINK_index_below_threshold" if work.index <= threshold else
                      "heap_priority_exhausted")
        else:
            action, fallback = _fallback_action(req)
            deadline_miss = True
            work.fallback = fallback
            reason = "minimum_batch_unserved_deadline_fallback"
        route = "ACT"
        probe_value = probe_current_evpi = probe_reduction = probe_h_eff = probe_min_ess = None
        probe_model_draws = probe_fallbacks = None
        # Preserve the P5 hard-deadline fallback: an unserved request must not
        # incur posterior-sampling work or have its cached/greedy action replaced.
        if probe_enabled and not deadline_miss:
            probe = probe_arena_n(
                req.model, legal_actions=req.legal_actions,
                remaining_reuse_decisions=probe_remaining_reuse_decisions,
                context_frequencies=(req.probe_context_frequencies
                                     if req.probe_context_frequencies is not None
                                     else probe_context_frequencies),
                h_eff_scale=probe_h_eff_scale, n_models=probe_n_models,
                seed=next_agent_seed(req.agent_id),
            )
            action, route = probe.action, probe.route
            reason = f"{reason};{probe.reason}"
            selected_probe = max(probe.probe_values, key=lambda x: (x.probe_value, -x.action))
            probe_value = float(selected_probe.probe_value)
            probe_current_evpi = float(probe.current_evpi)
            probe_reduction = float(selected_probe.evpi_reduction)
            probe_h_eff = float(selected_probe.h_eff)
            all_ess = [e for item in probe.probe_values for e in item.ess_by_response]
            probe_min_ess = float(min(all_ess)) if all_ess else None
            probe_model_draws = int(probe.posterior_model_draws)
            probe_fallbacks = int(probe.fallback_resamples)
        output.append(AgentAllocation(
            agent_id=req.agent_id, action=int(action), route=route,
            simulations=work.simulations, batches=work.batches,
            raw_think_index=float(work.raw_index),
            think_index=float(work.index),
            evpi=float(work.evpi),
            computational_regret=float(work.computational_regret), crr=float(work.crr),
            deadline_miss=deadline_miss, fallback=fallback,
            urgency=float(req.urgency), deadline=req.deadline,
            q_estimates=tuple(float(x) for x in work.q),
            reason=reason, raw_evpi=float(work.raw_evpi),
            crr_status=work.crr_status, probe_value=probe_value,
            probe_current_evpi=probe_current_evpi, probe_evpi_reduction=probe_reduction, probe_h_eff=probe_h_eff,
            probe_min_ess=probe_min_ess,
            probe_posterior_model_draws=probe_model_draws,
            probe_fallback_resamples=probe_fallbacks, service_age=req.service_age,
        ))
    spent = tick_budget - remaining
    if spent < 0 or spent > tick_budget:
        raise AssertionError("allocator violated the hard tick budget")
    return AllocationResult("global_think_heap", tick_budget, spent, remaining,
                            batch_size, tuple(output), heap_pops)


def _largest_remainder(total: int, weights: Sequence[float]) -> list[int]:
    if total < 0:
        raise ValueError("total must be non-negative")
    w = np.asarray(weights, dtype=float)
    if w.ndim != 1 or len(w) == 0 or not np.all(np.isfinite(w)) or np.any(w < 0):
        raise ValueError("weights must be a non-empty finite non-negative vector")
    if float(w.sum()) <= 0:
        w = np.ones_like(w)
    exact = total * w / w.sum()
    alloc = np.floor(exact).astype(int)
    remainder = total - int(alloc.sum())
    order = sorted(range(len(w)), key=lambda i: (-(exact[i] - alloc[i]), i))
    for i in order[:remainder]:
        alloc[i] += 1
    return [int(x) for x in alloc]


def allocate_baseline(
    requests: Sequence[AgentRequest], tick_budget: int, *,
    strategy: str, batch_size: int = 8, seed: int = 0,
    n_models: int = 256, mc_samples: int = 128, kg_estimator: str = "mc",
) -> AllocationResult:
    """Run one of the four master-plan allocation baselines.

    Strategies: ``equal_split``, ``entropy_proportional``,
    ``per_agent_adaptive_equal_share`` (P4 local VOC), and ``round_robin``.
    All methods use the same indivisible batch cost and exact tick budget.
    """
    if strategy not in ("equal_split", "entropy_proportional",
                        "per_agent_adaptive_equal_share", "round_robin"):
        raise ValueError("unknown allocation baseline")
    _validate_common(requests, tick_budget, batch_size, 1)
    if kg_estimator not in ("mc", "exact") or (kg_estimator == "exact" and batch_size > 6):
        raise ValueError("kg_estimator must be mc, or exact with batch_size <= 6")
    if isinstance(mc_samples, bool) or not isinstance(mc_samples, int) or mc_samples < 16:
        raise ValueError("mc_samples must be an integer >= 16")
    n_units = tick_budget // batch_size
    remaining = tick_budget - n_units * batch_size
    ordered = sorted(requests, key=_priority_key)
    scheduler_seed, next_agent_seed = _make_seed_streams(ordered, seed)
    allocations = [0] * len(ordered)

    if strategy == "equal_split":
        base_share, remainder_units = divmod(n_units, len(ordered))
        allocations = [base_share + int(i < remainder_units) for i in range(len(ordered))]
    elif strategy == "entropy_proportional":
        weights = [r.model.entropy() for r in ordered]
        allocations = _largest_remainder(n_units, weights)
    elif strategy == "round_robin":
        start = scheduler_seed % len(ordered)
        for j in range(n_units):
            allocations[(start + j) % len(ordered)] += 1
    else:
        # Equal total budget shares; local P4 THINK/VOC decides how much of
        # each share to spend. Remainder units are distributed by priority.
        shares = [n_units // len(ordered)] * len(ordered)
        for i in range(n_units % len(ordered)):
            shares[i] += 1
        out = []
        for req, units in zip(ordered, shares):
            if units == 0:
                action, fallback = _fallback_action(req)
                out.append(AgentAllocation(req.agent_id, action, "ACT", 0, 0, 0, 0,
                    0, 0, 0, True, fallback, req.urgency, req.deadline,
                    tuple(float(x) for x in np.einsum("ij,ij->i", req.model.mean(), np.asarray(PAYOFF)))))
                continue
            result = route_think(
                req.model, legal_actions=req.legal_actions,
                mode="budget_constrained", lambda_c=0.0,
                simulation_budget=units * batch_size, batch_size=batch_size,
                min_batches=1, seed=next_agent_seed(req.agent_id),
                n_models=n_models, force_full_budget=True,
                kg_mc_samples=mc_samples, kg_estimator=kg_estimator,
            )
            q = np.einsum("ij,ij->i", req.model.mean(), np.asarray(PAYOFF, dtype=float))
            out.append(AgentAllocation(req.agent_id, result.action, "ACT",
                result.simulations, result.batches, result.think_index, result.think_index,
                result.evpi, result.computational_regret, result.crr,
                (result.batches == 0), "none" if result.batches else "greedy_posterior",
                req.urgency, req.deadline, tuple(float(x) for x in q),
                "local_VOC_completed" if result.batches else "no_batch_fallback",
                raw_evpi=result.raw_evpi, crr_status=result.crr_status))
        spent = sum(x.simulations for x in out)
        return AllocationResult(strategy, tick_budget, spent, tick_budget-spent,
                                batch_size, tuple(sorted(out, key=lambda x:x.agent_id)), 0)

    # Non-adaptive baselines use deterministic posterior-predictive rollout batches.
    output = []
    for i, req in enumerate(ordered):
        q = np.einsum("ij,ij->i", req.model.mean(), np.asarray(PAYOFF, dtype=float))
        sums = np.zeros(6); counts = np.zeros(6, dtype=int)
        # Shared fixed-budget local planner for equal/entropy/RR allocation:
        # cover legal root actions cyclically, then choose by posterior-mean-
        # regularized rollout estimates. Only the cross-agent batch assignment
        # differs between these allocation baselines.
        action_order = list(req.legal_actions)
        rotation = next_agent_seed(req.agent_id) % len(action_order)
        action_order = action_order[rotation:] + action_order[:rotation]
        for j in range(allocations[i]):
            action = action_order[j % len(action_order)]
            rng = np.random.default_rng(next_agent_seed(req.agent_id))
            outcome = rng.choice(5, size=batch_size, p=req.model.mean()[action])
            rewards = np.asarray(PAYOFF, dtype=float)[action, outcome]
            sums[action] += float(rewards.sum())
            counts[action] += batch_size
            q[action] = sums[action] / counts[action]
        action = max(req.legal_actions, key=lambda a: (q[a], -a))
        used = allocations[i] * batch_size
        output.append(AgentAllocation(
            req.agent_id, int(action), "ACT", used, allocations[i], 0.0, 0.0,
            0.0, 0.0, 0.0, allocations[i] == 0,
            "none" if allocations[i] else _fallback_action(req)[1],
            req.urgency, req.deadline, tuple(float(x) for x in q),
        ))
    spent = sum(x.simulations for x in output)
    return AllocationResult(strategy, tick_budget, spent, tick_budget-spent,
                            batch_size, tuple(sorted(output, key=lambda x:x.agent_id)), 0)


ALLOCATION_BASELINES = (
    "equal_split", "entropy_proportional",
    "per_agent_adaptive_equal_share", "round_robin",
)
