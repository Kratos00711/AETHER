"""Run P3 Arena-N rules, policy-library and prediction-relevance validation."""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import yaml

from triage.envs.arena_n import (
    ArenaState, PAYOFF, POLICY_NAMES, player_policy_distribution,
)
from triage.planners.baselines import uniform_model_action


def run(config_path: str = "configs/phase3/arena_n.yaml") -> dict:
    config = yaml.safe_load(Path(config_path).read_text(encoding="utf-8"))
    policies = tuple(config["policy_library"])
    if not policies or any(p not in POLICY_NAMES for p in policies):
        raise ValueError("config policy_library contains an unknown/empty policy list")
    payoff = np.asarray(config["payoff_matrix"], dtype=float)
    if payoff.shape != (6, 5) or not np.array_equal(payoff, np.asarray(PAYOFF, dtype=float)):
        raise ValueError("configured payoff_matrix must match the environment PAYOFF constant")
    state = ArenaState(**config["prediction_relevance"]["state"])
    # No boss action componentwise dominates another.
    dominance = []
    for i in range(6):
        for j in range(6):
            if i != j and np.all(payoff[i] >= payoff[j]) and np.any(payoff[i] > payoff[j]):
                dominance.append([i, j])
    if dominance:
        raise AssertionError(f"dominant-action pairs found: {dominance}")
    b0 = uniform_model_action()
    per_policy = {}
    margins = []
    for policy in policies:
        true_q = [
            float(np.dot(payoff[a], player_policy_distribution(policy, state, a)))
            for a in range(6)
        ]
        oracle_action = int(np.argmax(true_q))
        margin = float(true_q[oracle_action] - true_q[b0.action])
        margins.append(margin)
        per_policy[policy] = {
            "oracle_action": oracle_action,
            "uniform_model_action": b0.action,
            "oracle_value": true_q[oracle_action],
            "uniform_model_value": true_q[b0.action],
            "prediction_value_margin": margin,
        }
    result = {
        "testbed": "Arena-N stage-game rules validation",
        "configuration_path": config_path,
        "policy_count": len(policies),
        "dominance_pairs": dominance,
        "uniform_model_action": b0.action,
        "minimum_prediction_value_margin": min(margins),
        "mean_prediction_value_margin": float(np.mean(margins)),
        "all_policy_margins_positive": bool(all(x > 0 for x in margins)),
        "per_policy": per_policy,
        "scope_note": "Exact one-step oracle under the specified policy library and initial state; not a full match-regret result.",
    }
    return result


if __name__ == "__main__":
    result = run()
    out = Path("results/phase3_arena")
    out.mkdir(parents=True, exist_ok=True)
    (out / "P3_ARENA_VALIDATION.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
