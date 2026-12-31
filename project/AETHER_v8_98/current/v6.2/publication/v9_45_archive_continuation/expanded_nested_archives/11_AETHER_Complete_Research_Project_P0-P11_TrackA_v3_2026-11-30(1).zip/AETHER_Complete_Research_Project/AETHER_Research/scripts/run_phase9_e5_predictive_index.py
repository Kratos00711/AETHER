"""P9 E5 held-out CRR-to-compute-savings predictive-index study."""
from __future__ import annotations
import hashlib, json, os, platform, sys
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from triage.envs.arena_n import ArenaState, PAYOFF, player_policy_distribution
from triage.models.dirichlet_model import DirichletOpponentModel
from triage.planners.baselines import b3_fixed_budget_monte_carlo
from triage.planners.triage_policy import estimate_decomposition, route_think


def _seed(root: int, regime: int, replicate: int = 0, stream: int = 0) -> int:
    return int(np.random.SeedSequence([root, regime, replicate, stream]).generate_state(1)[0])


def _clone(model: DirichletOpponentModel) -> DirichletOpponentModel:
    out = DirichletOpponentModel(prior=model.prior, forgetting=model.forgetting)
    out.counts = model.counts.copy()
    return out


def _distribution(policy: str, state: ArenaState, action: int, *, mix: float,
                  alias: float, shift_at: int) -> np.ndarray:
    rows = np.asarray([player_policy_distribution(policy, state, a, shift_at=shift_at)
                       for a in range(6)], dtype=float)
    global_mean = rows.mean(axis=0)
    row = (1.0 - alias) * rows[action] + alias * global_mean
    return (1.0 - mix) * row + mix * np.full(5, 0.2)


def _make_model(policy: str, state: ArenaState, mix: float, alias: float,
                shift_at: int, seed: int, samples_per_context: int) -> DirichletOpponentModel:
    rng = np.random.default_rng(seed)
    model = DirichletOpponentModel()
    for action in range(6):
        p = _distribution(policy, state, action, mix=mix, alias=alias, shift_at=shift_at)
        observations = rng.choice(5, size=samples_per_context, p=p)
        for response in observations:
            model.update(action, int(response))
    return model


def _bootstrap_spearman(x: np.ndarray, y: np.ndarray, seed: int, reps: int) -> list[float]:
    rng = np.random.default_rng(seed)
    n = len(x)
    estimates = []
    for _ in range(reps):
        idx = rng.integers(0, n, size=n)
        if np.unique(x[idx]).size > 1 and np.unique(y[idx]).size > 1:
            estimates.append(float(spearmanr(x[idx], y[idx]).statistic))
    return [float(v) for v in np.quantile(estimates, [0.025, 0.975])] if estimates else [float("nan"), float("nan")]


def _regime_grid(cfg: dict) -> list[dict]:
    policies = cfg["test_only_policy_split"]["train_policies"] + cfg["test_only_policy_split"]["heldout_policies"]
    rows = []
    rid = 0
    for policy in policies:
        for mix in cfg["entropy_mix_grid"]:
            for alias in cfg["context_aliasing_grid"]:
                for shifted in cfg["shift_regimes"]:
                    for state_row in cfg["state_strata"]:
                        rows.append({"regime_id": rid, "policy": policy,
                            "entropy_mix": float(mix), "context_aliasing": float(alias),
                            "shifted": bool(shifted), "state_stratum": state_row["name"],
                            "player_hp": int(state_row["player_hp"]),
                            "distance": int(state_row["distance"]),
                            "split": "heldout_test" if policy in cfg["test_only_policy_split"]["heldout_policies"] else "train_dev"})
                        rid += 1
    return rows


def run(config_path: str = "configs/phase9/e5_predictive_index.json") -> dict:
    cfg = json.loads((ROOT / config_path).read_text(encoding="utf-8"))
    regimes = _regime_grid(cfg)
    heldout = [r for r in regimes if r["split"] == "heldout_test"]
    train = [r for r in regimes if r["split"] == "train_dev"]
    if len(heldout) < 100:
        raise ValueError("H5 requires at least 100 held-out regimes")
    payoff = np.asarray(PAYOFF, dtype=float)
    payoff_range = float(payoff.max() - payoff.min())
    regime_rows = []
    episode_rows = []
    for regime in regimes:
        is_heldout = regime["split"] == "heldout_test"
        pilot_root = int(cfg["pilot_seed_root"] if is_heldout else cfg["development_pilot_seed_root"])
        eval_root = int(cfg["evaluation_seed_root"] if is_heldout else cfg["development_seed_root"])
        replicate_count = int(cfg["evaluation_replicates_per_regime"] if is_heldout
                              else cfg["development_replicates_per_regime"])
        state = ArenaState(player_hp=regime["player_hp"], distance=regime["distance"])
        shift_at = int(cfg["shift_at"])
        model = _make_model(regime["policy"], state, regime["entropy_mix"],
            regime["context_aliasing"], shift_at,
            _seed(pilot_root, regime["regime_id"], 0, 0),
            int(cfg["pilot_samples_per_context"]))
        pilot = estimate_decomposition(model, n_models=int(cfg["posterior_models"]),
            rollout_count=int(cfg["pilot_rollout_count"]),
            seed=_seed(pilot_root, regime["regime_id"], 0, 1))
        eval_policy = regime["policy"]
        if regime["shifted"]:
            split_policies = (cfg["test_only_policy_split"]["heldout_policies"] if is_heldout
                              else cfg["test_only_policy_split"]["train_policies"])
            eval_policy = split_policies[(split_policies.index(regime["policy"])+1) % len(split_policies)]
        truth = np.stack([_distribution(eval_policy, state, a, mix=regime["entropy_mix"],
            alias=regime["context_aliasing"], shift_at=shift_at) for a in range(6)])
        q_true = np.einsum("ij,ij->i", truth, payoff)
        savings = []
        qualified_savings = []
        quality_diffs = []
        think_sims = []
        fixed_sims = []
        for rep in range(replicate_count):
            seed = _seed(eval_root, regime["regime_id"], rep)
            think = route_think(_clone(model), mode="budget_constrained", lambda_c=0.0,
                simulation_budget=int(cfg["simulation_budget"]),
                batch_size=int(cfg["batch_size"]), min_batches=1,
                seed=seed, n_models=int(cfg["posterior_models"]),
                kg_mc_samples=int(cfg["kg_mc_samples"]))
            fixed = b3_fixed_budget_monte_carlo(_clone(model), int(cfg["simulation_budget"]),
                legal_actions=tuple(range(6)), seed=seed+1,
                depth=int(cfg["fixed_mcts_depth"]), state=state)
            think_regret = max(0.0, float(q_true.max() - q_true[think.action])) / payoff_range
            fixed_regret = max(0.0, float(q_true.max() - q_true[fixed.action])) / payoff_range
            saved = (int(cfg["simulation_budget"]) - think.simulations) / int(cfg["simulation_budget"])
            quality_diff = think_regret - fixed_regret
            qualified = saved if quality_diff <= float(cfg["delta_normalized_regret"]) else 0.0
            savings.append(saved); qualified_savings.append(qualified)
            quality_diffs.append(quality_diff); think_sims.append(think.simulations); fixed_sims.append(fixed.simulations)
            episode_rows.append({"regime_id": regime["regime_id"], "split": regime["split"], "replicate": rep,
                "seed": seed, "think_action": think.action, "fixed_action": fixed.action,
                "think_regret_normalized": think_regret, "fixed_regret_normalized": fixed_regret,
                "think_minus_fixed_regret_normalized": quality_diff,
                "think_simulations": think.simulations, "fixed_simulations": fixed.simulations,
                "compute_savings_fraction": saved, "quality_qualified_savings_fraction": qualified})
        regime_rows.append({**regime, "evaluation_policy": eval_policy,
            "pilot_crr": float(pilot.crr), "pilot_evpi": float(pilot.evpi),
            "pilot_rcomp": float(pilot.computational_regret),
            "mean_compute_savings_fraction": float(np.mean(savings)),
            "mean_quality_qualified_savings_fraction": float(np.mean(qualified_savings)),
            "mean_think_minus_fixed_regret_normalized": float(np.mean(quality_diffs)),
            "fraction_noninferior_at_delta": float(np.mean(np.asarray(quality_diffs) <= float(cfg["delta_normalized_regret"]))),
            "mean_think_simulations": float(np.mean(think_sims)),
            "mean_fixed_simulations": float(np.mean(fixed_sims)),
            "n_evaluation_replicates": len(savings)})
    heldout_rows = [r for r in regime_rows if r["split"] == "heldout_test"]
    train_rows = [r for r in regime_rows if r["split"] == "train_dev"]
    x = np.asarray([r["pilot_crr"] for r in heldout_rows])
    y = np.asarray([r["mean_quality_qualified_savings_fraction"] for r in heldout_rows])
    rho = float(spearmanr(x, y).statistic)
    train_rho = float(spearmanr([r["pilot_crr"] for r in train_rows],
        [r["mean_quality_qualified_savings_fraction"] for r in train_rows]).statistic)
    result = {
        "run_id": cfg["run_id"], "phase": "P9-E5", "commit_hash": os.environ.get("AETHER_GIT_COMMIT"), "seed_role": str(cfg.get("seed_role", "development_only")),
        "master_plan_sha256": cfg["master_plan_sha256"],
        "config_path": config_path,
        "config_sha256": hashlib.sha256((ROOT/config_path).read_bytes()).hexdigest(),
        "source_sha256": {p: hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in cfg["source_files"]},
        "python": platform.python_version(), "design": cfg,
        "regime_counts": {"total_frozen": len(regimes), "train_dev": len(train), "heldout_test": len(heldout)},
        "heldout_primary": {"spearman_pilot_crr_vs_quality_qualified_savings": rho,
            "bootstrap_95_ci_by_regime": _bootstrap_spearman(x, y,
                int(cfg["evaluation_seed_root"])+71, int(cfg["bootstrap_replicates"])),
            "hypothesis_threshold": float(cfg["h5_spearman_threshold"]),
            "h5_threshold_met": bool(rho >= float(cfg["h5_spearman_threshold"]))},
        "development_descriptive_only": {"n_regimes": len(train_rows),
            "spearman_pilot_crr_vs_quality_qualified_savings": train_rho,
            "not_used_for_h5_decision": True},
        "secondary": {"spearman_pilot_crr_vs_unqualified_compute_savings": float(
            spearmanr(x, [r["mean_compute_savings_fraction"] for r in heldout_rows]).statistic),
            "mean_quality_qualified_savings_fraction": float(y.mean()),
            "fraction_regimes_noninferior": float(np.mean([r["fraction_noninferior_at_delta"] >= 0.5 for r in heldout_rows]))},
        "regimes": regime_rows, "episode_records": episode_rows,
        "interpretation": "H5 is tested only on the 120 frozen held-out policy regimes. The 120 train/dev regimes are reported descriptively and cannot alter the frozen threshold. Qualified savings count simulation reduction only when THINK's normalized regret is within delta of the fixed-budget reference. Results are synthetic Arena-N evidence.",
    }
    return result


def main() -> None:
    result = run()
    out = ROOT / "results/phase9/E5_PREDICTIVE_INDEX_CONFIRMATORY_RESULTS.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if k not in ("regimes", "episode_records")}, indent=2))

if __name__ == "__main__":
    main()
