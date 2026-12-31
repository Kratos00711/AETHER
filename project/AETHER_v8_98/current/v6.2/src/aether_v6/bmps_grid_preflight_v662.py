"""Non-executing preflight for the Callaway et al. BMPS multi-option grid.

This module computes protocol coverage and workload estimates only. It never
runs episodes, optimizes weights, allocates seeds, or launches experiments.
"""
from __future__ import annotations

from math import comb, prod
from typing import Iterable
import numpy as np

PAPER_ARMS = (2, 3, 4, 5)
PAPER_HORIZON_TOTAL_ACTIONS = 25
PAPER_COST_MIN = 1e-4
PAPER_COST_MAX = 1e-1
PAPER_BO_ITERATIONS = 10
PAPER_TRAIN_EPISODES_PER_ITERATION = 1_000
PAPER_SELECTION_TOP_K = 5
PAPER_SELECTION_REPORTED_EPISODES = 5_000  # per-candidate vs pooled-total wording unresolved
PAPER_SELECTION_EPISODES_PER_CANDIDATE = PAPER_SELECTION_REPORTED_EPISODES  # legacy operational default only
PAPER_TEST_EPISODES = 2_000

PAPER_COMPARATOR_SET = (
    "BMPS", "optimal_metalevel_DP", "meta_greedy", "blinkered",
    "full_deliberation", "DQN",
)


def candidate_log_cost_grid(levels: int = 7) -> tuple[float, ...]:
    """Return a proposed log-spaced grid; not asserted to be paper's exact grid."""
    if not isinstance(levels, int) or isinstance(levels, bool) or levels < 2:
        raise ValueError("levels must be an integer >= 2")
    return tuple(float(x) for x in np.geomspace(PAPER_COST_MIN, PAPER_COST_MAX, levels))


def preflight_bmps_grid(
    costs: Iterable[float],
    *,
    arms: Iterable[int] = PAPER_ARMS,
    horizon: int = PAPER_HORIZON_TOTAL_ACTIONS,
    bo_iterations: int = PAPER_BO_ITERATIONS,
    train_episodes_per_iteration: int = PAPER_TRAIN_EPISODES_PER_ITERATION,
    selection_top_k: int = PAPER_SELECTION_TOP_K,
    selection_episodes_per_candidate: int = PAPER_SELECTION_EPISODES_PER_CANDIDATE,
    test_episodes: int = PAPER_TEST_EPISODES,
    mc_samples_per_feature_call: int = 3_000,
    missing_comparators: Iterable[str] = ("DQN",),
) -> dict:
    """Validate a proposed grid and calculate nominal episode/MC workload.

    The exact discrete cost values are not enumerated in the paper text; callers
    must provide them explicitly. This report labels the supplied set as a
    protocol choice unless an independent source establishes exact values.
    """
    arm_values = tuple(arms)
    cost_values = tuple(float(c) for c in costs)
    if not arm_values or any(not isinstance(k, (int, np.integer)) or isinstance(k, (bool, np.bool_)) or k not in PAPER_ARMS for k in arm_values):
        raise ValueError("arms must be a nonempty subset of the paper's {2,3,4,5}")
    if len(set(arm_values)) != len(arm_values):
        raise ValueError("arm counts must be unique")
    if not cost_values or any(not np.isfinite(c) or not PAPER_COST_MIN <= c <= PAPER_COST_MAX for c in cost_values):
        raise ValueError("costs must be finite, nonempty, and within [1e-4, 1e-1]")
    if len(set(cost_values)) != len(cost_values):
        raise ValueError("cost values must be unique")
    if tuple(sorted(cost_values)) != cost_values:
        raise ValueError("cost values must be sorted ascending")
    if horizon != PAPER_HORIZON_TOTAL_ACTIONS:
        raise ValueError("paper multi-option horizon is 25 total metalevel actions")
    int_fields = {
        "bo_iterations": bo_iterations,
        "train_episodes_per_iteration": train_episodes_per_iteration,
        "selection_top_k": selection_top_k,
        "selection_episodes_per_candidate": selection_episodes_per_candidate,
        "test_episodes": test_episodes,
        "mc_samples_per_feature_call": mc_samples_per_feature_call,
    }
    for name, value in int_fields.items():
        if not isinstance(value, (int, np.integer)) or isinstance(value, (bool, np.bool_)) or int(value) < 1:
            raise ValueError(f"{name} must be a positive integer")
    if selection_top_k > bo_iterations:
        raise ValueError("selection_top_k cannot exceed BO proposals")

    episodes_per_condition = (
        bo_iterations * train_episodes_per_iteration
        + selection_top_k * selection_episodes_per_candidate
        + test_episodes
    )
    condition_count = len(arm_values) * len(cost_values)
    max_computations = horizon - 1
    rows_per_feature_call_total = episodes_per_condition * max_computations * mc_samples_per_feature_call
    scalar_beta_draw_upper_bound = rows_per_feature_call_total * sum(arm_values) * len(cost_values)
    # Number of integer success/failure-count vectors reachable with <= h-1
    # Bernoulli observations, a combinatorial upper bound on DP cache states.
    dp_state_bounds = {
        str(k): comb(max_computations + 2 * int(k), 2 * int(k))
        for k in arm_values
    }
    missing = tuple(sorted(set(str(x) for x in missing_comparators)))

    return {
        "classification": "NON_EXECUTING_DEVELOPMENT_PREFLIGHT_NOT_REPLICATION",
        "source": "Callaway et al. (2018), Learning to Select Computations, Section 4.2.1-4.2.2",
        "source_reported": {
            "arms": list(PAPER_ARMS),
            "horizon_total_actions": PAPER_HORIZON_TOTAL_ACTIONS,
            "max_computations": PAPER_HORIZON_TOTAL_ACTIONS - 1,
            "cost_range": [PAPER_COST_MIN, PAPER_COST_MAX],
            "bo_iterations": PAPER_BO_ITERATIONS,
            "train_episodes_per_iteration": PAPER_TRAIN_EPISODES_PER_ITERATION,
            "selection_top_k": PAPER_SELECTION_TOP_K,
            "selection_episode_wording_number": PAPER_SELECTION_REPORTED_EPISODES,
            "selection_per_candidate_vs_pooled_total": "ambiguous_in_source_text",
            "test_episodes_per_condition": PAPER_TEST_EPISODES,
            "exact_discrete_cost_values_in_text": False,
            "comparators": list(PAPER_COMPARATOR_SET),
        },
        "proposed_protocol": {
            "arms": list(arm_values),
            "costs": list(cost_values),
            "cost_grid_status": "USER_OR_REVIEWER_SPECIFIED_NOT_ASSERTED_AS_PAPER_EXACT",
            "horizon_total_actions": int(horizon),
            "max_computations": int(max_computations),
            "bo_iterations": int(bo_iterations),
            "train_episodes_per_iteration": int(train_episodes_per_iteration),
            "selection_top_k": int(selection_top_k),
            "selection_episodes_per_candidate": int(selection_episodes_per_candidate),
            "selection_budget_interpretation": "legacy_declared_per_candidate_variant_not_source_resolved",
            "test_episodes_per_condition": int(test_episodes),
            "mc_samples_per_feature_call": int(mc_samples_per_feature_call),
        },
        "workload": {
            "conditions": int(condition_count),
            "episodes_per_condition": int(episodes_per_condition),
            "total_episodes": int(condition_count * episodes_per_condition),
            "max_feature_calls_per_episode": int(max_computations),
            "max_posterior_draw_rows_per_condition": int(rows_per_feature_call_total),
            "upper_bound_scalar_beta_draws_across_grid": int(scalar_beta_draw_upper_bound),
            "interpretation": "Conservative upper bounds; actual episodes may stop early and the exact number of feature calls is policy-dependent.",
        },
        "exact_dp_state_upper_bounds": dp_state_bounds,
        "missing_comparators": list(missing),
        "ready_for_paper_scale_execution": False,
        "blocking_reasons": [
            "DQN comparator is not implemented in the active package.",
            "Exact discrete cost values are not specified in the paper text and must be independently resolved before freezing the grid.",
            "The GP-BO optimizer settings are not source-code-equivalent to the authors' implementation.",
            "Feature Monte Carlo sample count is an implementation choice, not a paper-reported budget.",
            "No complete exact-DP feasibility demonstration exists for all arm counts at horizon 25.",
            "No matched compute-count and end-to-end wall-clock accounting has been completed.",
            "No independent reviewer approval or confirmatory authorization exists.",
        ],
    }
