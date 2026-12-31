"""Deterministic synthetic depth-2 BMPS lookahead check against exact DP.

This utility uses no random seeds and is not an experiment, power analysis,
protocol approval, or independent oracle implementation.
"""
from __future__ import annotations

import json
from itertools import product
from pathlib import Path

from aether_v6.bmps_bounded_lookahead_v926 import choose_bounded_lookahead_action
from aether_v6.bmps_horizon_aware_reference_v925 import choose_horizon_aware_reference_action


STATES = tuple(
    {
        "name": f"two_arm_a{a0}_{a1}_b{b0}_{b1}",
        "alpha": (a0, a1), "beta": (b0, b1),
    }
    for a0, a1, b0, b1 in product(range(1, 4), repeat=4)
) + (
    {"name": "asymmetric_three_arm", "alpha": (2, 2, 1), "beta": (1, 2, 3)},
)
COSTS = (0.005, 0.02, 0.05, 0.10)
REMAINING = (2, 3, 4, 5, 6)


def exact_value_of_first_action(alpha, beta, cost: float, remaining: int, action) -> float:
    """Evaluate one forced first action with exact optimal continuation."""
    stop_value = max(a / (a + b) for a, b in zip(alpha, beta))
    if action is None:
        return float(stop_value)
    i = int(action)
    p = alpha[i] / (alpha[i] + beta[i])
    success_alpha = list(alpha)
    success_alpha[i] += 1
    failure_beta = list(beta)
    failure_beta[i] += 1
    success = choose_horizon_aware_reference_action(
        success_alpha, beta, cost, remaining - 1
    )["bellman_value"]
    failure = choose_horizon_aware_reference_action(
        alpha, failure_beta, cost, remaining - 1
    )["bellman_value"]
    return float(-cost + p * success + (1.0 - p) * failure)


def exact_first_action_values(alpha, beta, cost: float, remaining: int) -> list[float]:
    return [exact_value_of_first_action(alpha, beta, cost, remaining, action)
            for action in [None, *range(len(alpha))]]


def evaluate_grid() -> dict:
    rows = []
    for state in STATES:
        alpha, beta = state["alpha"], state["beta"]
        for cost in COSTS:
            for remaining in REMAINING:
                candidate = choose_bounded_lookahead_action(
                    alpha, beta, cost, remaining, lookahead_depth=2
                )
                oracle = choose_horizon_aware_reference_action(
                    alpha, beta, cost, remaining
                )
                candidate_exact_value = exact_value_of_first_action(
                    alpha, beta, cost, remaining, candidate["action"]
                )
                regret = max(0.0, oracle["bellman_value"] - candidate_exact_value)
                exact_action_values = exact_first_action_values(alpha, beta, cost, remaining)
                exact_best_value = max(exact_action_values)
                tie_tolerance = 1e-12
                exact_optimal_actions = [
                    "STOP" if action is None else f"COMPUTE_ARM_{action}"
                    for action, value in zip([None, *range(len(alpha))], exact_action_values)
                    if abs(value - exact_best_value) <= tie_tolerance
                ]
                rows.append({
                    "state": state["name"], "alpha": list(alpha), "beta": list(beta),
                    "cost": cost, "remaining_computations": remaining,
                    "lookahead_depth": candidate["lookahead_depth_used"],
                    "candidate_action": candidate["action_label"],
                    "oracle_action": oracle["action_label"],
                    "action_agreement": candidate["action"] == oracle["action"],
                    "exact_optimal_actions_within_tolerance": exact_optimal_actions,
                    "within_exact_oracle_optimal_set": candidate["action_label"] in exact_optimal_actions,
                    "exact_optimal_action_tie_count": len(exact_optimal_actions),
                    "exact_tie_tolerance": tie_tolerance,
                    "exact_first_action_values_stop_then_arm_order": exact_action_values,
                    "candidate_exact_continuation_value": candidate_exact_value,
                    "oracle_value": oracle["bellman_value"],
                    "exact_decision_regret": regret,
                    "candidate_truncated_value": candidate["bounded_value"],
                    "states_expanded_candidate": candidate["states_expanded"],
                    "states_expanded_oracle": oracle["states_expanded"],
                })
    regrets = [row["exact_decision_regret"] for row in rows]
    return {
        "schema": "aether.bmps-depth2-exact-oracle-development.v1",
        "classification": "DEVELOPMENT_ONLY_DETERMINISTIC_SYNTHETIC_NOT_PROTOCOL_APPROVAL",
        "oracle": "same-repository exact finite-horizon Beta-Bernoulli DP; not an independent implementation",
        "candidate": "bounded Bellman lookahead depth 2 with posterior-best-mean truncation",
        "seed_generation": "none; deterministic state grid",
        "grid": {
            "states": list(STATES), "costs": list(COSTS),
            "remaining_computations": list(REMAINING),
            "two_arm_state_lattice": "all alpha_1, alpha_2, beta_1, beta_2 in {1,2,3}",
        },
        "summary": {
            "cells": len(rows),
            "action_agreements": sum(row["action_agreement"] for row in rows),
            "action_agreement_fraction": sum(row["action_agreement"] for row in rows) / len(rows),
            "within_oracle_optimal_set_count": sum(row["within_exact_oracle_optimal_set"] for row in rows),
            "max_exact_decision_regret": max(regrets),
            "mean_exact_decision_regret": sum(regrets) / len(regrets),
            "cells_with_positive_regret_gt_1e_12": sum(value > 1e-12 for value in regrets),
            "cells_with_multiple_exact_optimal_actions": sum(
                row["exact_optimal_action_tie_count"] > 1 for row in rows
            ),
            "depth2_matches_exact_when_horizon_is_two": all(
                row["action_agreement"] and row["exact_decision_regret"] <= 1e-12
                for row in rows if row["remaining_computations"] == 2
            ),
        },
        "rows": rows,
        "limitations": [
            "Small deterministic state/cost grid does not establish performance on the proposed benchmark distribution.",
            "The exact DP is from the same repository and is not an independently implemented oracle.",
            "Action agreement and exact decision regret here do not close source-fidelity, resource-parity, power, stability, or independent-review gates.",
            "No confirmatory seeds, experiments, or Stage 2 gate decisions are produced.",
        ],
    }


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    output = root / "results" / "dev" / "bmps_depth2_exact_oracle_development_v944.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    result = evaluate_grid()
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(output), "summary": result["summary"]}, indent=2))


if __name__ == "__main__":
    main()
