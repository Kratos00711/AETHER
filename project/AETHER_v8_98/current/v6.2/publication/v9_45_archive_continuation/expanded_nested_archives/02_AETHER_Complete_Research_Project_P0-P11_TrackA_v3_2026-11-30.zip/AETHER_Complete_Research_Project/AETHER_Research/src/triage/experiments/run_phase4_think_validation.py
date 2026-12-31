"""Run P4 THINK-router validation and paired dev-seed comparisons."""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import yaml
from scipy.stats import wilcoxon

from triage.envs.arena_n import ArenaDuel, POLICY_NAMES, legal_boss_actions
from triage.models.dirichlet_model import DirichletOpponentModel
from triage.planners.baselines import b5_kg_only, b6_entropy_threshold
from triage.planners.triage_policy import route_think


def run(n_seeds: int | None = None, decisions: int | None = None,
        config_path: str = "configs/phase4/think_router.yaml") -> dict:
    config = yaml.safe_load(Path(config_path).read_text(encoding="utf-8"))
    n_seeds = int(config["n_seeds_per_policy"] if n_seeds is None else n_seeds)
    decisions = int(config["decisions_per_run"] if decisions is None else decisions)
    simulation_budget = int(config["simulation_budget_per_decision"])
    batch_size = int(config["batch_size"])
    posterior_models = int(config["posterior_models"])
    mode = str(config["mode"])
    lambda_c = float(config["lambda_c"])
    seed_base = int(config["seed_base"])
    policy_stride = int(config["policy_stride"])
    bootstrap_resamples = int(config["bootstrap_resamples"])
    bootstrap_seed = int(config["bootstrap_seed"])
    policies = tuple(config["policy_library"])
    if not policies or any(policy not in POLICY_NAMES for policy in policies):
        raise ValueError("config policy_library contains an unknown/empty policy list")
    if n_seeds < 1 or decisions < 1 or simulation_budget < 0 or batch_size < 1:
        raise ValueError("invalid P4 experiment dimensions or budget")
    records = []
    methods = ("P4_THINK", "B5_KG", "B6_entropy")
    # Dev-only deterministic seeds; no test-seed claim is made here.
    for policy_idx, policy in enumerate(policies):
        for seed in range(n_seeds):
            seed0 = seed_base + policy_idx * policy_stride + seed
            for method in methods:
                duel = ArenaDuel(policy, seed0)
                model = DirichletOpponentModel()
                total_reward = 0.0
                total_sims = 0
                for decision in range(decisions):
                    legal = legal_boss_actions(duel.state)
                    if not legal:
                        break
                    if method == "P4_THINK":
                        result = route_think(
                            model, legal_actions=legal, mode=mode,
                            lambda_c=lambda_c, simulation_budget=simulation_budget,
                            batch_size=batch_size, min_batches=1,
                            seed=seed0 + decision * 101, n_models=posterior_models,
                        )
                        action, sims = result.action, result.simulations
                    elif method == "B5_KG":
                        result = b5_kg_only(model, legal, seed=seed0 + decision * 101,
                                            max_samples=simulation_budget)
                        action, sims = result.action, result.simulations
                    else:
                        result = b6_entropy_threshold(model, legal, entropy_threshold=0.75,
                            max_samples=simulation_budget, seed=seed0 + decision * 101)
                        action, sims = result.action, result.simulations
                    step = duel.step(action)
                    model.update(action, step.player_action)
                    total_reward += step.reward
                    total_sims += sims
                records.append({
                    "policy": policy, "seed": seed0, "method": method,
                    "total_reward": total_reward, "simulations": total_sims,
                    "decisions": decision + 1,
                })
    summaries = {}
    for method in methods:
        vals = [r["total_reward"] for r in records if r["method"] == method]
        sims = [r["simulations"] for r in records if r["method"] == method]
        summaries[method] = {
            "mean_total_reward": float(np.mean(vals)),
            "std_total_reward": float(np.std(vals, ddof=1)),
            "mean_simulations": float(np.mean(sims)),
            "runs": len(vals),
        }
    paired = {}
    lookup = {(r["policy"], r["seed"], r["method"]): r["total_reward"] for r in records}
    for baseline in ("B5_KG", "B6_entropy"):
        diffs = []
        for policy in policies:
            for seed in range(n_seeds):
                seed0 = seed_base + policies.index(policy) * policy_stride + seed
                diffs.append(lookup[(policy, seed0, "P4_THINK")] -
                             lookup[(policy, seed0, baseline)])
        diff_array = np.asarray(diffs, dtype=float)
        bootstrap_rng = np.random.default_rng(bootstrap_seed)
        boot = np.mean(bootstrap_rng.choice(
            diff_array, size=(bootstrap_resamples, len(diff_array)), replace=True
        ), axis=1)
        p_value = float(wilcoxon(diff_array).pvalue) if np.any(diff_array != 0) else 1.0
        p4_sims = [r["simulations"] for r in records if r["method"] == "P4_THINK"]
        base_sims = [r["simulations"] for r in records if r["method"] == baseline]
        paired[baseline] = {
            "mean_paired_reward_difference": float(np.mean(diff_array)),
            "paired_bootstrap_95ci": [float(x) for x in np.quantile(boot, [0.025, 0.975])],
            "wilcoxon_signed_rank_p": p_value,
            "positive_fraction": float(np.mean(diff_array > 0)),
            "tie_fraction": float(np.mean(diff_array == 0)),
            "mean_p4_simulations": float(np.mean(p4_sims)),
            "mean_baseline_simulations": float(np.mean(base_sims)),
            "n_pairs": len(diffs),
        }
    return {
        "phase": "P4 THINK router dev validation",
        "configuration_path": config_path,
        "seed_role": "development only",
        "n_seeds_per_policy": n_seeds,
        "decisions_per_run": decisions,
        "summaries": summaries,
        "paired_comparisons": paired,
        "records": records,
        "interpretation": "Performance comparisons are pilot diagnostics; do not use as test-set evidence or claim superiority without uncertainty analysis and frozen protocol.",
    }


if __name__ == "__main__":
    result = run()
    out = Path("results/phase4_think")
    out.mkdir(parents=True, exist_ok=True)
    (out / "P4_THINK_DEV_RESULTS.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k:v for k,v in result.items() if k != "records"}, indent=2))
