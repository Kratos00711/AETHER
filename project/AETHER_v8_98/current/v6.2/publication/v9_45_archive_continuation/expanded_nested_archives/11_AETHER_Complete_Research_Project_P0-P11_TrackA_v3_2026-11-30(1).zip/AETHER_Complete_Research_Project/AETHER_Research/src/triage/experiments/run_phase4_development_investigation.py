"""Controlled P4 THINK development investigation; never uses test seeds."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import yaml
from scipy.stats import wilcoxon

from triage.envs.arena_n import ArenaDuel, PAYOFF, POLICY_NAMES, legal_boss_actions
from triage.models.dirichlet_model import DirichletOpponentModel
from triage.planners.baselines import b5_kg_only, b6_entropy_threshold
from triage.planners.triage_policy import _action_kg, _action_kg_exact, route_think


VARIANTS = {
    "P4_crr_mc_lambda_002": {"kind": "think", "power": 1.0, "estimator": "mc", "mode": "cost_penalised", "lambda": 0.02},
    "P4_sqrt_crr_mc_lambda_002": {"kind": "think", "power": 0.5, "estimator": "mc", "mode": "cost_penalised", "lambda": 0.02},
    "P4_no_crr_mc_lambda_002": {"kind": "think", "power": 0.0, "estimator": "mc", "mode": "cost_penalised", "lambda": 0.02},
    "P4_crr_exactkg_lambda_002": {"kind": "think", "power": 1.0, "estimator": "exact", "mode": "cost_penalised", "lambda": 0.02},
    "P4_crr_lambda_005": {"kind": "think", "power": 1.0, "estimator": "mc", "mode": "cost_penalised", "lambda": 0.05},
    "P4_crr_lambda_010": {"kind": "think", "power": 1.0, "estimator": "mc", "mode": "cost_penalised", "lambda": 0.10},
    "B5_KG": {"kind": "baseline"},
    "B6_entropy": {"kind": "baseline"},
}


def _stratified_bootstrap(records, method, reference, policies, *, seed, resamples):
    arrays = []
    for policy in policies:
        lookup = {(r["seed"], r["method"]): r["total_reward"] for r in records if r["policy"] == policy}
        seeds = sorted({r["seed"] for r in records if r["policy"] == policy})
        arrays.append(np.asarray([lookup[(s, method)] - lookup[(s, reference)] for s in seeds], dtype=float))
    observed = float(np.mean([a.mean() for a in arrays]))
    rng = np.random.default_rng(seed)
    boot = np.empty(resamples)
    for i in range(resamples):
        boot[i] = np.mean([rng.choice(a, size=len(a), replace=True).mean() for a in arrays])
    return observed, [float(x) for x in np.quantile(boot, [0.025, 0.975])]



def validate_kg_estimators(*, n_models: int = 40, mc_replicates: int = 4,
                           sample_sizes=(32, 64, 256, 1024),
                           batch_sizes=(2, 4), seed: int = 730019) -> dict:
    """Compare MC estimates with exact finite-batch enumeration on small cases."""
    rng = np.random.default_rng(seed)
    payoff = np.asarray(PAYOFF, dtype=float)
    output = {}
    for batch_size in batch_sizes:
        rows = {int(n): {"absolute_errors": [], "squared_errors": [], "action_agreements": []}
                for n in sample_sizes}
        for model_i in range(n_models):
            model = DirichletOpponentModel()
            model.counts[:] = rng.poisson(3.0, size=(6, 5)).astype(float)
            qhat = np.einsum("ij,ij->i", model.mean(), payoff)
            counts = np.zeros(6, dtype=int)
            legal = tuple(range(6))
            exact = np.asarray([_action_kg_exact(model, qhat, counts, a, legal, batch_size=batch_size)
                                for a in legal], dtype=float)
            exact_action = int(np.argmax(exact))
            for n_mc in sample_sizes:
                for rep in range(mc_replicates):
                    mc = np.asarray([
                        _action_kg(model, qhat, counts, a, legal, batch_size=batch_size,
                                   rng=np.random.default_rng(seed + model_i * 1000000 + batch_size * 100000 + n_mc * 100 + rep * 11 + a),
                                   mc_samples=int(n_mc), posterior_mean=model.mean())
                        for a in legal
                    ], dtype=float)
                    err = mc - exact
                    rows[int(n_mc)]["absolute_errors"].extend(np.abs(err).tolist())
                    rows[int(n_mc)]["squared_errors"].extend((err ** 2).tolist())
                    rows[int(n_mc)]["action_agreements"].append(float(int(np.argmax(mc)) == exact_action))
        output[str(batch_size)] = {str(n): {
            "mean_absolute_error": float(np.mean(v["absolute_errors"])),
            "root_mean_squared_error": float(np.sqrt(np.mean(v["squared_errors"]))),
            "exact_best_action_agreement": float(np.mean(v["action_agreements"])),
            "comparisons": len(v["absolute_errors"]),
        } for n, v in rows.items()}
    return {
        "reference": "exact enumeration of all 5^batch_size ordered outcomes under the posterior-predictive categorical distribution",
        "n_posterior_models": n_models, "mc_replicates_per_model": mc_replicates,
        "batch_size_results": output,
        "scope_note": "Validates the current posterior-predictive sample-mean one-batch KG implementation only; it does not establish equivalence to Gaussian KG or full Bayesian posterior-update KG.",
    }


def run(config_path: str = "configs/phase4/development_investigation.yaml") -> dict:
    cfg = yaml.safe_load(Path(config_path).read_text(encoding="utf-8"))
    variants = {name: dict(value) for name, value in VARIANTS.items()}
    reference_lambda = float(cfg.get("reference_lambda_c", 0.02))
    lambda_sweep = tuple(float(x) for x in cfg.get("lambda_sweep", (0.05, 0.10)))
    if len(lambda_sweep) != 2:
        raise ValueError("lambda_sweep must contain exactly two preconfigured thresholds")
    for name in ("P4_crr_mc_lambda_002", "P4_sqrt_crr_mc_lambda_002",
                 "P4_no_crr_mc_lambda_002", "P4_crr_exactkg_lambda_002"):
        variants[name]["lambda"] = reference_lambda
    variants["P4_crr_lambda_005"]["lambda"] = lambda_sweep[0]
    variants["P4_crr_lambda_010"]["lambda"] = lambda_sweep[1]
    n_seeds = int(cfg["n_seeds_per_policy"])
    decisions = int(cfg["decisions_per_run"])
    budget = int(cfg["simulation_budget_per_decision"])
    batch_size = int(cfg["batch_size"])
    policies = tuple(cfg["policy_library"])
    if not policies or any(p not in POLICY_NAMES for p in policies):
        raise ValueError("invalid policy library")
    if budget < batch_size or budget % batch_size:
        raise ValueError("simulation budget must be a positive multiple of batch size")
    records = []
    for policy_idx, policy in enumerate(policies):
        for seed_i in range(n_seeds):
            seed0 = int(cfg["seed_base"] + policy_idx * cfg["policy_stride"] + seed_i)
            for method, variant in variants.items():
                duel = ArenaDuel(policy, seed0)
                model = DirichletOpponentModel()
                total_reward = 0.0
                total_sims = 0
                stop_reasons: dict[str, int] = {}
                crr_statuses: dict[str, int] = {}
                decisions_done = 0
                for decision in range(decisions):
                    legal = legal_boss_actions(duel.state)
                    if not legal:
                        break
                    decision_seed = seed0 + decision * 1009
                    if variant["kind"] == "think":
                        result = route_think(
                            model, legal_actions=legal, mode=variant["mode"],
                            lambda_c=float(variant["lambda"]),
                            simulation_budget=budget, batch_size=batch_size,
                            min_batches=1, seed=decision_seed,
                            n_models=int(cfg["posterior_models"]),
                            kg_mc_samples=int(cfg["kg_mc_samples"]),
                            kg_estimator=variant["estimator"],
                            crr_discount_power=float(variant["power"]),
                        )
                        action, sims = result.action, result.simulations
                        stop_reasons[result.reason] = stop_reasons.get(result.reason, 0) + 1
                        crr_statuses[result.crr_status] = crr_statuses.get(result.crr_status, 0) + 1
                    elif method == "B5_KG":
                        result = b5_kg_only(model, legal, seed=decision_seed, max_samples=budget)
                        action, sims = result.action, result.simulations
                    else:
                        result = b6_entropy_threshold(
                            model, legal, entropy_threshold=0.75,
                            max_samples=budget, seed=decision_seed,
                        )
                        action, sims = result.action, result.simulations
                    step = duel.step(action)
                    model.update(action, step.player_action)
                    total_reward += step.reward
                    total_sims += sims
                    decisions_done += 1
                    if step.done:
                        break
                records.append({
                    "policy": policy, "seed": seed0, "method": method,
                    "total_reward": total_reward, "simulations": total_sims,
                    "decisions": decisions_done, "stop_reasons": stop_reasons,
                    "crr_statuses": crr_statuses,
                })

    summaries = {}
    for method in variants:
        subset = [r for r in records if r["method"] == method]
        rewards = np.asarray([r["total_reward"] for r in subset], dtype=float)
        sims = np.asarray([r["simulations"] for r in subset], dtype=float)
        summaries[method] = {
            "runs": len(subset), "mean_total_reward": float(rewards.mean()),
            "std_total_reward": float(rewards.std(ddof=1)),
            "mean_simulations": float(sims.mean()),
            "median_simulations": float(np.median(sims)),
        }

    comparisons = {}
    reference = "P4_crr_mc_lambda_002"
    raw_p = []
    names = [m for m in variants if m != reference]
    for idx, method in enumerate(names):
        mean_diff, ci = _stratified_bootstrap(
            records, method, reference, policies,
            seed=int(cfg["bootstrap_seed"]) + idx,
            resamples=int(cfg["bootstrap_resamples"]),
        )
        diffs = []
        for policy in policies:
            by = {(r["seed"], r["method"]): r["total_reward"] for r in records if r["policy"] == policy}
            for seed in sorted({r["seed"] for r in records if r["policy"] == policy}):
                diffs.append(by[(seed, method)] - by[(seed, reference)])
        arr = np.asarray(diffs, dtype=float)
        pvalue = float(wilcoxon(arr).pvalue) if np.any(arr != 0) else 1.0
        raw_p.append(pvalue)
        comparisons[method] = {
            "contrast": f"{method} minus {reference}",
            "macro_mean_paired_reward_difference": mean_diff,
            "stratified_policy_bootstrap_95ci": ci,
            "pooled_paired_mean_difference": float(arr.mean()),
            "pooled_wilcoxon_p": pvalue,
            "cohen_dz": float(arr.mean() / arr.std(ddof=1)) if arr.std(ddof=1) > 0 else 0.0,
            "positive_fraction": float(np.mean(arr > 0)),
            "n_pairs": len(arr),
        }
    # Holm step-down adjustment across the complete comparison family.
    order = np.argsort(raw_p)
    adjusted = np.empty(len(raw_p), dtype=float)
    running = 0.0
    m = len(raw_p)
    for rank, index in enumerate(order):
        running = max(running, min(1.0, (m - rank) * raw_p[index]))
        adjusted[index] = running
    for method, p_adj in zip(names, adjusted):
        comparisons[method]["holm_adjusted_p"] = float(p_adj)

    per_policy = {}
    for policy in policies:
        per_policy[policy] = {}
        for method in variants:
            vals = [r["total_reward"] for r in records if r["policy"] == policy and r["method"] == method]
            per_policy[policy][method] = float(np.mean(vals))

    return {
        "project": "AETHER", "framework": "TRIAGE",
        "phase": "P4 controlled THINK development investigation (cost-penalised CRR ablation)",
        "seed_role": "development_only", "test_seeds_used": False,
        "config": cfg, "variants": variants,
        "kg_estimator_validation": validate_kg_estimators(),
        "summaries": summaries, "paired_comparisons_vs_canonical": comparisons,
        "per_policy_mean_reward": per_policy, "records": records,
        "interpretation": (
            "Development-only controlled ablations. CRR powers test discount sensitivity in cost-penalised mode; "
            "exact KG enumerates the same finite-batch posterior-predictive sample-mean "
            "estimator used by Monte Carlo and is not full Bayesian posterior-update KG. "
            "Lambda values are engineering sensitivity settings, not frozen protocol values. "
            "No test-seed or confirmatory claim is made."
        ),
    }


if __name__ == "__main__":
    result = run()
    out = Path("results/phase4")
    out.mkdir(parents=True, exist_ok=True)
    (out / "P4_DEVELOPMENT_INVESTIGATION.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"summaries": result["summaries"],
                      "paired_comparisons_vs_canonical": result["paired_comparisons_vs_canonical"]}, indent=2))
