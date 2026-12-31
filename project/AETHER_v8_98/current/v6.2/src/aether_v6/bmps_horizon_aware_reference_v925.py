"""Finite-horizon BMPS reference-action audit (v9.25).

This module exposes exact_meta_dp's Bellman-optimal first action as a
small-state development oracle and measures disagreement with the v9.19
one-step EVPI candidate. It is not a scalable replacement policy and does
not itself constitute a full AETHER implementation.
"""
from __future__ import annotations

import numpy as np
from .bmps import exact_meta_dp
from .aether_bmps_adapter_v919 import choose_aether_bmps_action


def choose_horizon_aware_reference_action(alpha, beta, cost: float, remaining: int,
                                          *, max_states: int | None = None) -> dict:
    """Return exact finite-horizon Bayes-adaptive first action.

    `remaining` is the number of computation opportunities before mandatory
    STOP, so the DP's total action horizon is remaining + 1.
    """
    if isinstance(remaining, (bool, np.bool_)) or not isinstance(remaining, (int, np.integer)) or remaining < 0:
        raise ValueError("remaining must be a non-negative integer")
    result = exact_meta_dp(alpha, beta, cost, horizon=int(remaining) + 1,
                           max_states=max_states)
    return {
        "action": result["optimal_action"],
        "action_label": result["action_label"],
        "bellman_value": float(result["value"]),
        "stop_value": float(result["stop_value"]),
        "best_computation_value": result["best_computation_value"],
        "remaining_computations": int(remaining),
        "total_actions_including_stop": int(remaining) + 1,
        "states_expanded": int(result["states"]),
        "oracle": "exact_meta_dp",
        "classification": "development_only_exact_small_state_reference",
    }


def audit_horizon_aware_agreement(*, states=None, costs=(0.005, 0.02, 0.05),
                                  horizons=(0, 1, 2, 3, 4), mc_samples=2048,
                                  candidate_seed=92500, max_states=250000):
    """Compare the one-step candidate to exact first actions on a frozen grid."""
    if states is None:
        states = [
            {"name": "symmetric_prior", "alpha": [1, 1], "beta": [1, 1]},
            {"name": "three_arm_imbalanced", "alpha": [2, 2, 1], "beta": [1, 2, 3]},
            {"name": "clear_leader", "alpha": [8, 2], "beta": [2, 8]},
            {"name": "close_posterior", "alpha": [6, 4], "beta": [5, 5]},
        ]
    if not isinstance(mc_samples, int) or isinstance(mc_samples, bool) or mc_samples < 128:
        raise ValueError("mc_samples must be an integer >= 128")
    if not isinstance(candidate_seed, int) or isinstance(candidate_seed, bool) or candidate_seed < 0:
        raise ValueError("candidate_seed must be a non-negative integer")
    rows = []
    for si, state in enumerate(states):
        a = np.asarray(state["alpha"], dtype=np.int64)
        b = np.asarray(state["beta"], dtype=np.int64)
        if a.ndim != 1 or len(a) < 2 or b.shape != a.shape or np.any(a <= 0) or np.any(b <= 0):
            raise ValueError(f"invalid state {state.get('name', si)}")
        for ci, cost in enumerate(costs):
            if not np.isfinite(cost) or cost < 0:
                raise ValueError("costs must be finite and non-negative")
            for horizon in horizons:
                if not isinstance(horizon, int) or isinstance(horizon, bool) or horizon < 0:
                    raise ValueError("horizons must be non-negative integers")
                oracle = choose_horizon_aware_reference_action(a, b, float(cost), horizon,
                                                               max_states=max_states)
                candidate = choose_aether_bmps_action(
                    a, b, float(cost), horizon, mc_samples=mc_samples,
                    seed=candidate_seed + si * 10000 + ci * 100 + horizon)
                candidate_action = candidate.action
                rows.append({
                    "state": state["name"], "alpha": a.tolist(), "beta": b.tolist(),
                    "cost": float(cost), "remaining_computations": horizon,
                    "oracle_action": oracle["action_label"],
                    "candidate_action": "STOP" if candidate_action is None else f"COMPUTE_ARM_{candidate_action}",
                    "action_agreement": oracle["action"] == candidate_action,
                    "oracle_bellman_value": oracle["bellman_value"],
                    "oracle_states_expanded": oracle["states_expanded"],
                    "candidate_mc_samples": mc_samples,
                })
    agreements = sum(r["action_agreement"] for r in rows)
    # Horizon sensitivity is assessed by distinct oracle action labels within
    # each state/cost slice, not by assuming every slice must change.
    slices = {}
    for row in rows:
        slices.setdefault((row["state"], row["cost"]), []).append(row)
    horizon_sensitive = [
        {"state": key[0], "cost": key[1],
         "oracle_actions_by_horizon": [r["oracle_action"] for r in values],
         "has_action_change": len({r["oracle_action"] for r in values}) > 1}
        for key, values in slices.items()
    ]
    return {
        "classification": "development_only_oracle_agreement_audit_not_confirmatory",
        "oracle": "exact_meta_dp finite-horizon Bellman optimum for independent Beta-Bernoulli arms",
        "candidate": "v9.19 one-step expected-EVPI-reduction heuristic",
        "design": {"states": states, "costs": list(map(float, costs)),
                   "remaining_computations": list(horizons), "candidate_mc_samples": mc_samples,
                   "candidate_seed_base": candidate_seed, "max_states": max_states},
        "rows": rows,
        "summary": {"cells": len(rows), "action_agreements": agreements,
                    "action_agreement_fraction": agreements / len(rows) if rows else None,
                    "oracle_horizon_slices": len(horizon_sensitive),
                    "horizon_sensitive_slices": sum(x["has_action_change"] for x in horizon_sensitive)},
        "horizon_sensitivity": horizon_sensitive,
        "limitations": [
            "Exact DP is an exponential small-state oracle; it is not claimed scalable to the full benchmark horizon/grid.",
            "Action agreement is not policy-value equivalence.",
            "Candidate uses finite Monte Carlo estimates; this grid does not establish population-wide decision stability.",
            "This oracle comparison does not establish general AETHER R_comp or EVPI + R_comp closure.",
            "No confirmatory seeds, superiority claims, or external-validity claims are produced."
        ]
    }
