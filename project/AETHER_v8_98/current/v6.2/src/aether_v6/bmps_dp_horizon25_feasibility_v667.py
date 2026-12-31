"""Analytical horizon-25 exact-DP feasibility audit (v6.67).

No horizon-25 dynamic program is executed. Counts are exact combinatorics;
resource projections are explicitly heuristic and tied to one retained probe.
"""
from __future__ import annotations
from math import comb
from typing import Any


def exact_reachable_state_count(arms: int, computations: int) -> int:
    """Count all Beta-count vectors reachable in <= computations outcomes.

    For k independent Bernoulli arms, each computation increments exactly one
    of 2*k nonnegative success/failure counters. The number of vectors with
    total increment <= n is C(n + 2*k, 2*k). The remaining-horizon coordinate
    is determined by the total increments and adds no independent states.
    """
    if isinstance(arms, bool) or not isinstance(arms, int) or arms < 1:
        raise ValueError("arms must be a positive integer")
    if isinstance(computations, bool) or not isinstance(computations, int) or computations < 0:
        raise ValueError("computations must be a non-negative integer")
    return comb(computations + 2 * arms, 2 * arms)


def build_horizon25_feasibility_report(*, empirical_states: int = 19_448,
                                       empirical_peak_bytes: int = 3_570_872,
                                       empirical_seconds: float = 0.236648469,
                                       arms_values: tuple[int, ...] = (2, 3, 4, 5),
                                       total_actions: int = 25) -> dict[str, Any]:
    """Build a non-executing feasibility envelope from the retained h=8 probe."""
    if any(isinstance(x, bool) or not isinstance(x, int) or x <= 0
           for x in (empirical_states, empirical_peak_bytes)):
        raise ValueError("empirical state and byte counts must be positive integers")
    if empirical_seconds <= 0:
        raise ValueError("empirical_seconds must be positive")
    if isinstance(total_actions, bool) or not isinstance(total_actions, int) or total_actions < 1:
        raise ValueError("total_actions must be a positive integer")
    computations = total_actions - 1
    bytes_per_state = empirical_peak_bytes / empirical_states
    seconds_per_state = empirical_seconds / empirical_states
    rows = []
    for arms in arms_values:
        states = exact_reachable_state_count(arms, computations)
        rows.append({
            "arms": arms,
            "total_actions": total_actions,
            "max_computations": computations,
            "exact_reachable_count_state_upper_bound": states,
            "estimated_python_tracemalloc_bytes_at_empirical_rate": int(states * bytes_per_state),
            "estimated_seconds_at_empirical_rate": states * seconds_per_state,
            "classification": "analytical_state_count_plus_single_probe_linear_extrapolation_not_measured",
        })
    return {
        "version": "v6.67",
        "audit": "bmps_horizon25_exact_dp_feasibility",
        "execution_performed": False,
        "state_count_derivation": "stars_and_bars: C(computations + 2*arms, 2*arms)",
        "empirical_anchor": {
            "source_artifact": "results/dev/bmps_exact_dp_resource_probe_v663.json",
            "arms": 5,
            "total_actions": 8,
            "visited_states": empirical_states,
            "python_tracemalloc_peak_bytes": empirical_peak_bytes,
            "elapsed_seconds": empirical_seconds,
            "bytes_per_state": bytes_per_state,
            "seconds_per_state": seconds_per_state,
        },
        "conditions": rows,
        "limitations": [
            "state counts are exact for the current count-state representation and horizon",
            "memory and runtime are linear extrapolations from one k=5,h=8 observation, not measurements or guarantees",
            "tracemalloc excludes some native/process memory and is not peak RSS",
            "hardware, interpreter, allocator, cache behavior and recursion overhead may change resource use",
            "no h=25 exact DP, paper-scale benchmark or confirmatory run was executed",
        ],
        "decision": "do_not_schedule_current_python_lru_cache_exact_dp_at_h25_without_a_separate_memory_and_runtime_budget_or_a_re-engineered_solver",
    }
