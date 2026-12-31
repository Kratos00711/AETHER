"""P9 E2 confirmatory THINK study on held-out Arena-N opponent policies."""
from __future__ import annotations
import hashlib
import os
import json
import platform
from pathlib import Path
import sys

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from triage.envs.arena_n import ArenaDuel, PAYOFF, player_policy_distribution, legal_boss_actions
from triage.models.dirichlet_model import DirichletOpponentModel
from triage.planners.baselines import (
    b3_fixed_budget_monte_carlo, b4_sequential_halving, b5_kg_only,
    b6_entropy_threshold, b7_lucb_stop,
)
from triage.planners.triage_policy import route_think

METHODS = ("P4_THINK", "B3_high_budget_reference", "B4_sequential_halving",
           "B5_KG_only", "B6_entropy_threshold", "B7_LUCB_stop")
PAYOFF_RANGE = float(np.max(PAYOFF) - np.min(PAYOFF))


def _seed(root: int, policy_i: int, rep: int, method_i: int = 0) -> int:
    return int(np.random.SeedSequence([root, policy_i, rep, method_i]).generate_state(1)[0])


def _bootstrap(values: np.ndarray, seed: int, reps: int = 20_000) -> list[float]:
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(values), size=(reps, len(values)))
    return [float(x) for x in np.quantile(values[idx].mean(axis=1), [0.025, 0.975])]


def run(config_path: str = "configs/phase9/e2_think.yaml") -> dict:
    cfg = yaml.safe_load((ROOT / config_path).read_text(encoding="utf-8"))
    policies = tuple(cfg["heldout_test_policies"])
    if not policies or any(p not in ("test_sparse_counter", "test_guarded_reactive",
                                      "test_switchback", "test_state_aware") for p in policies):
        raise ValueError("E2 must use only P8-frozen test-only policies")
    n = int(cfg["episodes_per_policy"])
    budget = int(cfg["simulation_budget"])
    high_budget = int(cfg["high_budget_reference"])
    if n < 30 or budget < 6 or high_budget <= budget:
        raise ValueError("invalid confirmatory E2 design")
    rows = []
    for pi, policy in enumerate(policies):
        for rep in range(n):
            env_seed = _seed(int(cfg["seed_root"]), pi, rep)
            for mi, method in enumerate(METHODS):
                duel = ArenaDuel(policy, seed=env_seed)
                model = DirichletOpponentModel()
                total_regret = total_reward = total_sims = 0.0
                decisions = 0
                for decision_i in range(int(cfg["max_decisions"])):
                    legal = legal_boss_actions(duel.state)
                    if not legal:
                        break
                    q_true = {
                        a: float(np.dot(np.asarray(PAYOFF[a], dtype=float),
                                        np.asarray(player_policy_distribution(
                                            policy, duel.state, a, shift_at=duel.shift_at), dtype=float)))
                        for a in legal
                    }
                    decision_seed = _seed(int(cfg["seed_root"]), pi, rep, mi * 1000 + decision_i + 1)
                    if method == "P4_THINK":
                        result = route_think(
                            model, legal_actions=legal, mode="budget_constrained", lambda_c=0.0,
                            simulation_budget=budget, batch_size=int(cfg["batch_size"]),
                            min_batches=1, seed=decision_seed,
                            n_models=int(cfg["posterior_models"]),
                            kg_mc_samples=int(cfg["kg_mc_samples"]),
                        )
                    elif method == "B3_high_budget_reference":
                        result = b3_fixed_budget_monte_carlo(
                            model, high_budget, legal_actions=legal, seed=decision_seed,
                            depth=int(cfg["mcts_depth"]), state=duel.state)
                    elif method == "B4_sequential_halving":
                        result = b4_sequential_halving(model, budget, legal_actions=legal, seed=decision_seed)
                    elif method == "B5_KG_only":
                        result = b5_kg_only(model, legal_actions=legal, seed=decision_seed, max_samples=budget)
                    elif method == "B6_entropy_threshold":
                        result = b6_entropy_threshold(model, legal_actions=legal,
                            entropy_threshold=float(cfg["entropy_threshold"]), max_samples=budget,
                            seed=decision_seed)
                    else:
                        result = b7_lucb_stop(model, legal_actions=legal,
                            max_samples=budget, delta=float(cfg["lucb_delta"]), seed=decision_seed)
                    action = int(result.action)
                    if action not in legal:
                        raise AssertionError(f"{method} selected illegal action {action}")
                    total_regret += max(0.0, max(q_true.values()) - q_true[action]) / PAYOFF_RANGE
                    total_sims += int(result.simulations)
                    step = duel.step(action)
                    model.update(action, step.player_action)
                    total_reward += float(step.reward)
                    decisions += 1
                rows.append({"policy": policy, "replicate": rep, "env_seed": env_seed,
                    "method": method, "decisions": decisions,
                    "mean_normalized_decision_regret": total_regret / max(1, decisions),
                    "cumulative_reward": total_reward, "simulations": int(total_sims),
                    "simulations_per_decision": total_sims / max(1, decisions)})
    lookup = {(r["policy"], r["replicate"], r["method"]): r for r in rows}
    diff_by_policy = {
        policy: np.asarray([
            lookup[(policy, rep, "P4_THINK")]["mean_normalized_decision_regret"] -
            lookup[(policy, rep, "B3_high_budget_reference")]["mean_normalized_decision_regret"]
            for rep in range(n)
        ], dtype=float) for policy in policies
    }
    diffs = np.concatenate(list(diff_by_policy.values()))
    boot_rng = np.random.default_rng(int(cfg["seed_root"]) + 900)
    boot_means = np.empty(20_000, dtype=float)
    for b in range(len(boot_means)):
        sample = [boot_rng.choice(values, size=len(values), replace=True)
                  for values in diff_by_policy.values()]
        boot_means[b] = np.concatenate(sample).mean()
    paired = {
        "n_pairs": len(diffs),
        "mean_p4_minus_high_reference_normalized_regret": float(diffs.mean()),
        "paired_two_sided_95_ci": [float(x) for x in np.quantile(boot_means, [0.025, 0.975])],
        "one_sided_95_upper_bound": float(np.quantile(boot_means, 0.95)),
        "delta_normalized_regret": float(cfg["delta_normalized_regret"]),
        "noninferior_at_delta": bool(np.quantile(boot_means, 0.95) <= float(cfg["delta_normalized_regret"])),
        "bootstrap_stratification": "resample episodes within held-out policy, then equally combine policies",
    }
    summaries = {}
    for method in METHODS:
        subset = [r for r in rows if r["method"] == method]
        summaries[method] = {
            "episodes": len(subset),
            "mean_normalized_decision_regret": float(np.mean([r["mean_normalized_decision_regret"] for r in subset])),
            "mean_simulations_per_decision": float(np.mean([r["simulations_per_decision"] for r in subset])),
            "mean_cumulative_reward": float(np.mean([r["cumulative_reward"] for r in subset])),
        }
    baseline_sims = {m: summaries[m]["mean_simulations_per_decision"] for m in METHODS[2:]}
    simulation_savings = {}
    for mi, method in enumerate(METHODS[2:]):
        sim_diffs_by_policy = {
            policy: np.asarray([
                lookup[(policy,rep,"P4_THINK")]["simulations_per_decision"] -
                lookup[(policy,rep,method)]["simulations_per_decision"]
                for rep in range(n)
            ],dtype=float) for policy in policies
        }
        sim_diffs = np.concatenate(list(sim_diffs_by_policy.values()))
        rng = np.random.default_rng(int(cfg["seed_root"])+1200+mi)
        boot = np.empty(10_000,dtype=float)
        for b in range(len(boot)):
            boot[b] = np.concatenate([rng.choice(v,size=len(v),replace=True)
                                      for v in sim_diffs_by_policy.values()]).mean()
        simulation_savings[method] = {
            "mean_p4_minus_baseline_simulations_per_decision":float(sim_diffs.mean()),
            "paired_bootstrap_95_ci":[float(x) for x in np.quantile(boot,[0.025,0.975])],
            "p4_uses_fewer_simulations":bool(np.quantile(boot,0.95)<0),
            "baseline_mean_simulations_per_decision":baseline_sims[method],
            "bootstrap_stratification":"resample episodes within held-out policy"}
    result = {
        "run_id": cfg["run_id"], "phase": "P9-E2", "commit_hash": os.environ.get("AETHER_GIT_COMMIT"), "seed_role": str(cfg.get("seed_role", "development_only")),
        "master_plan_sha256": cfg["master_plan_sha256"], "config_path": config_path,
        "config_sha256": hashlib.sha256((ROOT / config_path).read_bytes()).hexdigest(),
        "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
                          for p in cfg["source_files"]},
        "python": platform.python_version(), "design": cfg,
        "heldout_policies": list(policies), "summaries": summaries,
        "noninferiority_vs_high_budget_reference": paired,
        "simulation_savings_vs_baselines": simulation_savings,
        "records": rows,
        "interpretation": "Confirmatory evidence is limited to the frozen synthetic Arena-N policies and this one-step normalized regret endpoint. No external-game generalization is implied.",
    }
    return result


def main() -> None:
    result = run()
    out = ROOT / "results/phase9/E2_THINK_CONFIRMATORY_RESULTS.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "records"}, indent=2))

if __name__ == "__main__":
    main()
