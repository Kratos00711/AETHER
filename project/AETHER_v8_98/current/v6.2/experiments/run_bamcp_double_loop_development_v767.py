"""Low-compute 1,000-step Double-loop BAMCP integration smoke (development only).

This checks the environment/planner/real-observation lifecycle. It does not
reproduce the paper's 0.25 s/step planning-time sweep or its tuned simulation
counts, and one trajectory is not a performance estimate.
"""
from __future__ import annotations
import json
import statistics
import time
from pathlib import Path

from aether_v6.bamcp_double_loop_planner_v766 import DoubleLoopBAMCPPlanner
from aether_v6.bamcp_double_loop_v764 import (
    DISCOUNT, ENVIRONMENT_STEPS, START_STATE, true_step,
)


def run(*, steps: int = ENVIRONMENT_STEPS, simulations_per_decision: int = 10,
        max_depth: int = 32, seed: int = 76705) -> dict:
    planner = DoubleLoopBAMCPPlanner(
        rollout_learning_rate=0.1,  # Explicit AETHER development setting; not source-specified.
        gamma=DISCOUNT, rollout_epsilon=0.5, exploration_constant=3.0,
    )
    rng_state = seed
    state = START_STATE
    rewards = []
    plan_times = []
    chosen_actions = []
    sampled_rows = []
    for t in range(steps):
        # Deterministic seed derivation keeps the diagnostic exactly replayable.
        rng_state = (6364136223846793005 * rng_state + 1442695040888963407) % (2**64)
        t0 = time.perf_counter()
        action, diag = planner.plan(
            state, simulations=simulations_per_decision,
            seed=rng_state, max_depth=max_depth,
        )
        plan_times.append(time.perf_counter() - t0)
        next_state, reward = true_step(state, action)
        planner.observe_real_transition(state, action, next_state, reward)
        state = next_state
        rewards.append(reward)
        chosen_actions.append(action)
        sampled_rows.append(diag["mean_lazy_rows_per_simulation"])

    ordered = sorted(plan_times)
    p95_index = max(0, min(len(ordered) - 1, int(0.95 * len(ordered)) - 1))
    return {
        "schema": "aether.bamcp-double-loop-development-run.v1",
        "classification": "DEVELOPMENT_INTEGRATION_SMOKE_NOT_CONFIRMATORY_NOT_PAPER_REPRODUCTION",
        "seed": seed,
        "environment_steps": steps,
        "simulations_per_decision": simulations_per_decision,
        "max_search_depth": max_depth,
        "gamma": DISCOUNT,
        "uct_exploration_constant": 3.0,
        "rollout_epsilon": 0.5,
        "rollout_learning_rate": 0.1,
        "rollout_learning_rate_status": "AETHER engineering setting; paper Appendix B does not specify this exact value",
        "total_undiscounted_reward": sum(rewards),
        "mean_reward_per_step": statistics.fmean(rewards) if rewards else 0.0,
        "reward_by_100_step_block": [sum(rewards[i:i+100]) for i in range(0, len(rewards), 100)],
        "action_counts": {"a": chosen_actions.count(0), "b": chosen_actions.count(1)},
        "planning_time_seconds": {
            "mean": statistics.fmean(plan_times) if plan_times else 0.0,
            "median": statistics.median(plan_times) if plan_times else 0.0,
            "p95_nearest_rank": ordered[p95_index] if ordered else 0.0,
            "max": max(plan_times) if plan_times else 0.0,
        },
        "mean_lazy_rows_sampled_per_simulation": statistics.fmean(sampled_rows) if sampled_rows else 0.0,
        "posterior_transition_observations": planner.real_steps,
        "limitations": [
            "Single deterministic environment trajectory; not an estimator of expected performance.",
            "10 simulations/decision and max depth 32 are bounded development settings, not paper's 10–10,000 sweep.",
            "No claim of meeting the paper's 0.25 seconds/step cap; timing is machine-local.",
            "No comparison against SBOSS, BEB, BFS3 or reported BAMCP return.",
            "No confirmatory seeds, tuning campaign, or gate promotion.",
        ],
    }


if __name__ == "__main__":
    result = run()
    out = Path(__file__).resolve().parents[1] / "results" / "dev" / "bamcp_double_loop_development_v767.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
