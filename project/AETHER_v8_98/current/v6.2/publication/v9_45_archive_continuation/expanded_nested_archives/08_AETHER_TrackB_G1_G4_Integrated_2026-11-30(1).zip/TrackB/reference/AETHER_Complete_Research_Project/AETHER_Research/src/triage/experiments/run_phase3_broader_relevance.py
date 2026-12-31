"""Broader development-only P3 prediction-relevance experiment.

Tests exact policy-aware one-step oracle vs uniform-model greedy across
state strata and paired full trajectories. This is a rules-level oracle
diagnostic, not a learned-model generalisation claim.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.stats import wilcoxon

from triage.envs.arena_n import (
    ArenaDuel, ArenaState, PAYOFF, POLICY_NAMES, legal_boss_actions,
    player_policy_distribution,
)
from triage.planners.baselines import uniform_model_action


STATES = {
    "initial": ArenaState(),
    "low_player_hp": ArenaState(boss_hp=10, player_hp=3, distance=1, phase=1, tick=6),
    "low_boss_hp": ArenaState(boss_hp=3, player_hp=10, distance=1, phase=0, tick=6),
    "close_range": ArenaState(distance=0, tick=4),
    "far_range": ArenaState(distance=2, tick=4),
    "cooldown": ArenaState(cooldown=1, tick=4),
    "windup": ArenaState(windup=1, tick=4),
    "late_episode": ArenaState(tick=10),
}

GROUPS = {
    "stationary_stateful": ("aggressive", "defensive", "evasive", "mixed_stochastic", "random_legal", "heldout_unseen"),
    "non_markov": ("pattern_non_markov", "cycle_non_markov"),
    "reactive": ("reactive_counter", "reactive_mirror"),
    "shifting": ("shift_aggressive_to_evasive", "shift_defensive_to_aggressive"),
}


def _true_q(policy: str, state: ArenaState, legal: tuple[int, ...], shift_at: int) -> np.ndarray:
    values = np.full(6, -np.inf, dtype=float)
    payoff = np.asarray(PAYOFF, dtype=float)
    for action in legal:
        probs = player_policy_distribution(
            policy, state, action, episode_step=state.tick, shift_at=shift_at
        )
        values[action] = float(np.dot(payoff[action], probs))
    return values


def _bootstrap_mean_ci(values: np.ndarray, *, seed: int, resamples: int = 10000) -> list[float]:
    if len(values) < 2:
        return [float(values.mean()), float(values.mean())]
    rng = np.random.default_rng(seed)
    means = rng.choice(values, size=(resamples, len(values)), replace=True).mean(axis=1)
    return [float(x) for x in np.quantile(means, [0.025, 0.975])]


def run(*, n_seeds: int = 30, max_decisions: int = 16, seed_base: int = 820000,
        bootstrap_resamples: int = 10000) -> dict:
    if n_seeds < 2 or max_decisions < 1:
        raise ValueError("n_seeds >= 2 and max_decisions >= 1 required")
    policies = tuple(POLICY_NAMES)
    state_rows: list[dict] = []
    trajectory_rows: list[dict] = []

    # Exact, state-conditional oracle-vs-uniform action-value margins.
    for policy_idx, policy in enumerate(policies):
        for state_name, state in STATES.items():
            legal = legal_boss_actions(state)
            if not legal:
                continue
            # shift_at=5 is the deterministic reference for state-grid diagnostics.
            q = _true_q(policy, state, legal, shift_at=5)
            oracle_action = max(legal, key=lambda a: (q[a], -a))
            uniform_action = uniform_model_action(legal).action
            state_rows.append({
                "policy": policy,
                "policy_group": next(g for g, ps in GROUPS.items() if policy in ps),
                "state": state_name,
                "legal_actions": list(legal),
                "oracle_action": int(oracle_action),
                "uniform_action": int(uniform_action),
                "oracle_value": float(q[oracle_action]),
                "uniform_value": float(q[uniform_action]),
                "oracle_minus_uniform_value": float(q[oracle_action] - q[uniform_action]),
            })

    # Paired trajectories: same episode seed and therefore common random-number
    # stream; each method observes its own state after actions diverge.
    for policy_idx, policy in enumerate(policies):
        group = next(g for g, ps in GROUPS.items() if policy in ps)
        for seed_i in range(n_seeds):
            episode_seed = seed_base + policy_idx * 10000 + seed_i
            run_metrics = {}
            for method in ("policy_oracle", "uniform_model"):
                duel = ArenaDuel(policy, episode_seed)
                total_reward = 0.0
                cumulative_oracle_regret = 0.0
                nll_true = 0.0
                nll_uniform = 0.0
                brier_true = 0.0
                brier_uniform = 0.0
                decisions = 0
                for _ in range(max_decisions):
                    state = duel.state
                    legal = legal_boss_actions(state)
                    if not legal:
                        break
                    q = _true_q(policy, state, legal, duel.shift_at)
                    oracle_action = max(legal, key=lambda a: (q[a], -a))
                    chosen = oracle_action if method == "policy_oracle" else uniform_model_action(legal).action
                    cumulative_oracle_regret += float(q[oracle_action] - q[chosen])
                    response_probs = np.asarray(player_policy_distribution(
                        policy, state, chosen, episode_step=state.tick, shift_at=duel.shift_at
                    ), dtype=float)
                    step = duel.step(chosen)
                    y = np.zeros(5, dtype=float)
                    y[step.player_action] = 1.0
                    # Score both predictors on this exact same chosen-action context.
                    nll_true -= float(np.log(max(response_probs[step.player_action], 1e-15)))
                    nll_uniform -= float(np.log(0.2))
                    brier_true += float(np.sum((response_probs - y) ** 2))
                    brier_uniform += float(np.sum((np.full(5, 0.2) - y) ** 2))
                    total_reward += step.reward
                    decisions += 1
                    if step.done:
                        break
                denom = max(1, decisions)
                run_metrics[method] = {
                    "total_reward": total_reward,
                    "cumulative_oracle_regret": cumulative_oracle_regret,
                    "mean_nll_true_same_context": nll_true / denom,
                    "mean_nll_uniform_same_context": nll_uniform / denom,
                    "mean_brier_true_same_context": brier_true / denom,
                    "mean_brier_uniform_same_context": brier_uniform / denom,
                    "decisions": decisions,
                }
            oracle = run_metrics["policy_oracle"]
            uniform = run_metrics["uniform_model"]
            trajectory_rows.append({
                "policy": policy,
                "policy_group": group,
                "seed": episode_seed,
                "oracle_minus_uniform_reward": oracle["total_reward"] - uniform["total_reward"],
                "uniform_cumulative_oracle_regret": uniform["cumulative_oracle_regret"],
                "oracle_cumulative_oracle_regret": oracle["cumulative_oracle_regret"],
                "oracle_context_true_nll": oracle["mean_nll_true_same_context"],
                "oracle_context_uniform_nll": oracle["mean_nll_uniform_same_context"],
                "oracle_context_true_brier": oracle["mean_brier_true_same_context"],
                "oracle_context_uniform_brier": oracle["mean_brier_uniform_same_context"],
                "uniform_context_true_nll": uniform["mean_nll_true_same_context"],
                "uniform_context_uniform_nll": uniform["mean_nll_uniform_same_context"],
                "uniform_context_true_brier": uniform["mean_brier_true_same_context"],
                "uniform_context_uniform_brier": uniform["mean_brier_uniform_same_context"],
                "oracle_decisions": oracle["decisions"],
                "uniform_decisions": uniform["decisions"],
            })

    state_values = np.asarray([r["oracle_minus_uniform_value"] for r in state_rows], dtype=float)
    disagreement_rows = [r for r in state_rows if r["oracle_action"] != r["uniform_action"]]
    by_group = {}
    for group in GROUPS:
        rows = [r for r in state_rows if r["policy_group"] == group]
        vals = np.asarray([r["oracle_minus_uniform_value"] for r in rows], dtype=float)
        by_group[group] = {
            "state_policy_cells": len(rows),
            "mean_margin": float(vals.mean()),
            "minimum_margin": float(vals.min()),
            "nonpositive_cells": int(np.sum(vals <= 0)),
            "action_disagreement_cells": int(sum(r["oracle_action"] != r["uniform_action"] for r in rows)),
        }

    differences = np.asarray([r["oracle_minus_uniform_reward"] for r in trajectory_rows], dtype=float)
    # Stratified bootstrap: resample seeds within each policy, then macro-average
    # policy means so large/variable policies cannot dominate the estimate.
    rng = np.random.default_rng(seed_base + 991)
    policy_arrays = [np.asarray([r["oracle_minus_uniform_reward"] for r in trajectory_rows if r["policy"] == p], dtype=float) for p in policies]
    boot = np.empty(bootstrap_resamples, dtype=float)
    for b in range(bootstrap_resamples):
        boot[b] = np.mean([rng.choice(arr, size=len(arr), replace=True).mean() for arr in policy_arrays])
    pvalue = float(wilcoxon(differences).pvalue) if np.any(differences != 0) else 1.0
    overall = {
        "paired_episodes": len(trajectory_rows),
        "macro_mean_oracle_minus_uniform_reward": float(np.mean([arr.mean() for arr in policy_arrays])),
        "stratified_policy_bootstrap_95ci": [float(x) for x in np.quantile(boot, [0.025, 0.975])],
        "pooled_mean_oracle_minus_uniform_reward": float(differences.mean()),
        "pooled_wilcoxon_p": pvalue,
        "fraction_oracle_reward_better": float(np.mean(differences > 0)),
        "mean_uniform_cumulative_oracle_regret": float(np.mean([r["uniform_cumulative_oracle_regret"] for r in trajectory_rows])),
        "mean_oracle_cumulative_oracle_regret": float(np.mean([r["oracle_cumulative_oracle_regret"] for r in trajectory_rows])),
        "oracle_policy_context_true_nll": float(np.mean([r["oracle_context_true_nll"] for r in trajectory_rows])),
        "oracle_policy_context_uniform_nll": float(np.mean([r["oracle_context_uniform_nll"] for r in trajectory_rows])),
        "oracle_policy_context_true_brier": float(np.mean([r["oracle_context_true_brier"] for r in trajectory_rows])),
        "oracle_policy_context_uniform_brier": float(np.mean([r["oracle_context_uniform_brier"] for r in trajectory_rows])),
        "uniform_policy_context_true_nll": float(np.mean([r["uniform_context_true_nll"] for r in trajectory_rows])),
        "uniform_policy_context_uniform_nll": float(np.mean([r["uniform_context_uniform_nll"] for r in trajectory_rows])),
        "uniform_policy_context_true_brier": float(np.mean([r["uniform_context_true_brier"] for r in trajectory_rows])),
        "uniform_policy_context_uniform_brier": float(np.mean([r["uniform_context_uniform_brier"] for r in trajectory_rows])),
    }
    per_policy = {}
    for policy_idx, policy in enumerate(policies):
        rows = [r for r in trajectory_rows if r["policy"] == policy]
        vals = np.asarray([r["oracle_minus_uniform_reward"] for r in rows], dtype=float)
        per_policy[policy] = {
            "n": len(rows),
            "mean_reward_difference": float(vals.mean()),
            "bootstrap_95ci": _bootstrap_mean_ci(vals, seed=seed_base + policy_idx + len(policy)),
            "mean_uniform_oracle_regret": float(np.mean([r["uniform_cumulative_oracle_regret"] for r in rows])),
            "mean_oracle_oracle_regret": float(np.mean([r["oracle_cumulative_oracle_regret"] for r in rows])),
        }
    return {
        "project": "AETHER",
        "framework": "TRIAGE",
        "phase": "P3 broader prediction-relevance development experiment",
        "seed_role": "development_only",
        "test_seeds_used": False,
        "config": {"n_seeds_per_policy": n_seeds, "max_decisions": max_decisions,
                   "seed_base": seed_base, "bootstrap_resamples": bootstrap_resamples,
                   "state_grid": list(STATES), "policy_groups": {k: list(v) for k, v in GROUPS.items()}},
        "state_conditional": {
            "policy_state_cells": len(state_rows),
            "mean_margin": float(state_values.mean()),
            "minimum_margin": float(state_values.min()),
            "nonpositive_cells": int(np.sum(state_values <= 0)),
            "action_disagreement_cells": len(disagreement_rows),
            "disagreement_cells_with_positive_margin": int(sum(r["oracle_minus_uniform_value"] > 0 for r in disagreement_rows)),
            "all_action_disagreement_cells_positive": bool(all(r["oracle_minus_uniform_value"] > 0 for r in disagreement_rows)),
            "all_policy_state_margins_positive": bool(np.all(state_values > 0)),
            "by_policy_group": by_group,
            "records": state_rows,
        },
        "trajectory": {"overall": overall, "per_policy": per_policy, "records": trajectory_rows},
        "interpretation": (
            "The state-grid test uses an exact policy-aware myopic oracle, not a learned predictor. "
            "Trajectory comparisons are paired development diagnostics under shared episode seeds; "
            "policy-oracle reward superiority is not a claim about a learned model's generalisation. "
            "Any nonpositive state-policy margins are reported rather than hidden."
        ),
    }


if __name__ == "__main__":
    result = run()
    out = Path("results/phase3")
    out.mkdir(parents=True, exist_ok=True)
    (out / "P3_BROADER_RELEVANCE_RESULTS.json").write_text(json.dumps(result, indent=2) + "\n")
    summary = {"state_conditional": {k: v for k, v in result["state_conditional"].items() if k != "records"},
               "trajectory": {"overall": result["trajectory"]["overall"], "per_policy": result["trajectory"]["per_policy"]}}
    print(json.dumps(summary, indent=2))
