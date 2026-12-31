"""Small, auditable helpers for fixed-budget allocator diagnostics."""
from __future__ import annotations
import itertools
from typing import Sequence

def feasible_allocations(candidate_budgets: Sequence[int], n_agents: int, total_budget: int):
    if n_agents < 1 or total_budget < 0 or not candidate_budgets:
        raise ValueError('invalid allocation dimensions')
    budgets=tuple(sorted(set(int(x) for x in candidate_budgets)))
    if budgets[0] < 1:
        raise ValueError('budgets must be positive')
    return [a for a in itertools.product(budgets, repeat=n_agents) if sum(a)==total_budget]

def payoff_range_horizon(spec) -> float:
    """Declared per-step payoff range times horizon for a GraphSpec."""
    max_reward=max(spec.stake*(p.base_reward+p.success_bonus+p.synergy_bonus)-p.cost
                   for p in spec.projects)
    min_reward=-spec.probe_cost
    scale=(max_reward-min_reward)*spec.horizon
    if scale <= 0:
        raise ValueError('normalization scale must be positive')
    return scale

def macro_normalized_return(values_by_agent, allocation, specs) -> float:
    if len(values_by_agent)!=len(specs) or len(allocation)!=len(specs):
        raise ValueError('agent dimensions do not match')
    total=0.0
    for i,(vals,b,spec) in enumerate(zip(values_by_agent,allocation,specs)):
        if b not in (8,16,32): raise ValueError('unsupported candidate budget')
        total += float(vals[{8:0,16:1,32:2}[b]]) / payoff_range_horizon(spec)
    return total/len(specs)

def oracle_allocation(values_by_agent, specs, candidate_budgets=(8,16,32), total_budget=96):
    allocations=feasible_allocations(candidate_budgets,len(specs),total_budget)
    if not allocations:
        raise ValueError('no feasible allocation')
    return max(allocations,key=lambda a:(macro_normalized_return(values_by_agent,a,specs),tuple(-x for x in a)))
