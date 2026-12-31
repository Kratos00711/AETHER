"""P9 E1 confirmatory T1 estimator calibration and CRN ablation."""
from __future__ import annotations
import hashlib, json, os, platform, sys
from pathlib import Path
import numpy as np
import yaml
from scipy.stats import spearmanr
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from aether.envs import T1Config
from aether.estimators.uncertainty import build_rollout_table, estimate_evpi, computational_regret_from_rollouts, posterior_mean_action_values


def _seed(root: int, *parts: int) -> int:
    return int(np.random.SeedSequence([root, *parts]).generate_state(1)[0])


def _bootstrap_mean_ci(values: np.ndarray, seed: int, reps: int = 20_000) -> list[float]:
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(values), size=(reps, len(values)))
    return [float(x) for x in np.quantile(values[idx].mean(axis=1), [0.025, 0.975])]


def _evpi_reference(cfg: T1Config, seed: int, samples: int = 2_000_000,
                    chunk: int = 100_000) -> dict:
    rng = np.random.default_rng(seed)
    alpha = np.asarray(cfg.prior, dtype=float)
    means = []
    for _ in range(samples // chunk):
        theta = np.stack([rng.dirichlet(alpha, size=chunk) for _ in range(3)], axis=1)
        q = np.einsum("...ab,ab->...a", theta, np.asarray(cfg.payoff, dtype=float))
        means.append(q.max(axis=1))
    vals = np.concatenate(means)
    base = float(np.max(posterior_mean_action_values(cfg)))
    return {"samples": int(len(vals)), "evpi": float(vals.mean() - base),
            "mc_standard_error": float(vals.std(ddof=1) / np.sqrt(len(vals))),
            "analytic_posterior_mean_q": posterior_mean_action_values(cfg).tolist(),
            "reference_is_analytic": False}


def run(config_path: str = "configs/phase9/e1_estimators.yaml") -> dict:
    cfg_data = yaml.safe_load((ROOT / config_path).read_text(encoding="utf-8"))
    cfg = T1Config(horizon=1, prior=tuple(cfg_data["prior"]))
    reference = _evpi_reference(cfg, int(cfg_data["reference_seed"]), int(cfg_data["reference_samples"]))
    rows = []
    for mi, n_models in enumerate(cfg_data["posterior_models"]):
        for ri, n_rollouts in enumerate(cfg_data["rollouts_per_model"]):
            for crn_i, crn in enumerate((True, False)):
                for rep in range(int(cfg_data["replicates_per_cell"])):
                    seed = _seed(int(cfg_data["seed_root"]), mi, rep)
                    table = build_rollout_table(cfg, n_models=int(n_models),
                        n_rollouts=int(n_rollouts), seed=seed,
                        common_random_numbers=crn)
                    evpi = estimate_evpi(table.theta, cfg)
                    rcomp = computational_regret_from_rollouts(table, cfg)
                    qbar = posterior_mean_action_values(cfg)
                    qhat = table.rollout_means.mean(axis=0)
                    rows.append({"posterior_models": int(n_models),
                        "rollouts_per_model": int(n_rollouts),
                        "common_random_numbers": crn, "replicate": rep, "seed": seed,
                        "evpi_nested_mc": evpi.nested_mc,
                        "evpi_split_sample": evpi.split_sample,
                        "evpi_error_normalized": (evpi.nested_mc - reference["evpi"]) / 2.0,
                        "rcomp": rcomp, "rcomp_normalized": rcomp / 2.0,
                        "mean_abs_qbar_error_normalized": float(np.abs(qhat-qbar).mean()/2.0),
                        "mean_action_covariance": float(np.mean(table.covariance[:, 0, 1:])),
                    })
    summaries = {}
    for m in cfg_data["posterior_models"]:
        summaries[str(m)] = {}
        for r in cfg_data["rollouts_per_model"]:
            summaries[str(m)][str(r)] = {}
            for crn in (True, False):
                sub = [x for x in rows if x["posterior_models"] == m and
                       x["rollouts_per_model"] == r and x["common_random_numbers"] is crn]
                ev = np.asarray([x["evpi_error_normalized"] for x in sub])
                rc = np.asarray([x["rcomp_normalized"] for x in sub])
                qe = np.asarray([x["mean_abs_qbar_error_normalized"] for x in sub])
                summaries[str(m)][str(r)]["crn" if crn else "independent"] = {
                    "n": len(sub), "mean_evpi_error_normalized": float(ev.mean()),
                    "evpi_rmse_normalized": float(np.sqrt(np.mean(ev**2))),
                    "evpi_error_ci95": _bootstrap_mean_ci(ev, int(cfg_data["seed_root"])+m+r+int(crn)),
                    "mean_rcomp_normalized": float(rc.mean()),
                    "rcomp_ci95": _bootstrap_mean_ci(rc, int(cfg_data["seed_root"])+m+r+10+int(crn)),
                    "mean_abs_qbar_error_normalized": float(qe.mean()),
                    "mean_action_covariance": float(np.mean([x["mean_action_covariance"] for x in sub])),
                }
    trends = {}
    for m in cfg_data["posterior_models"]:
        for crn in (True, False):
            means = [summaries[str(m)][str(r)]["crn" if crn else "independent"]["mean_rcomp_normalized"]
                     for r in cfg_data["rollouts_per_model"]]
            evpis = [summaries[str(m)][str(r)]["crn" if crn else "independent"]["mean_evpi_error_normalized"]
                     for r in cfg_data["rollouts_per_model"]]
            r_slope = float(np.polyfit(np.log2(cfg_data["rollouts_per_model"]), means, 1)[0])
            evpi_range = float(max(evpis) - min(evpis))
            evpi_rho = (float(spearmanr(cfg_data["rollouts_per_model"], evpis).statistic)
                        if np.ptp(evpis) > 1e-15 else None)
            r_rho = (float(spearmanr(cfg_data["rollouts_per_model"], means).statistic)
                     if np.ptp(means) > 1e-15 else None)
            trends[f"M{m}_{'crn' if crn else 'independent'}"] = {
                "rcomp_spearman_vs_rollouts": r_rho,
                "rcomp_slope_per_log2_rollout": r_slope,
                "rcomp_decreases_across_grid": bool(means[-1] < means[0]),
                "evpi_error_spearman_vs_rollouts": evpi_rho,
                "evpi_mean_range_normalized": evpi_range,
                "evpi_flat_across_rollout_budget": bool(evpi_range <= 1e-12),
                "rcomp_means_normalized": means, "evpi_error_means_normalized": evpis,
            }
    result = {
        "run_id": cfg_data["run_id"], "phase": "P9-E1", "commit_hash": os.environ.get("AETHER_GIT_COMMIT"), "seed_role": str(cfg_data.get("seed_role", "development_only")),
        "master_plan_sha256": cfg_data["master_plan_sha256"],
        "config_path": config_path,
        "config_sha256": hashlib.sha256((ROOT/config_path).read_bytes()).hexdigest(),
        "source_sha256": {p: hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in cfg_data["source_files"]},
        "python": platform.python_version(), "numpy": np.__version__,
        "design": cfg_data, "evpi_reference": reference, "summaries": summaries,
        "rollout_budget_trends": trends, "records": rows,
        "h1_operational_tolerance_normalized": float(cfg_data["h1_evpi_error_tolerance_normalized"]),
        "h1_evpi_tolerance_met_at_each_M": {
            str(m): bool(max(summaries[str(m)][str(r)]["crn"]["evpi_rmse_normalized"]
                              for r in cfg_data["rollouts_per_model"])
                          <= float(cfg_data["h1_evpi_error_tolerance_normalized"]))
            for m in cfg_data["posterior_models"]},
        "interpretation": "This confirms the one-step fixed-continuation estimator implementation only. The split-sample field is algebraically identical to nested MC when conditional Q and the posterior-mean baseline are analytic; it does not validate the full noisy multi-step split-sample estimator in Section 4.3.",
    }
    return result


def main() -> None:
    result = run()
    out = ROOT / "results/phase9/E1_ESTIMATOR_CONFIRMATORY_RESULTS.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if k != "records"}, indent=2))

if __name__ == "__main__":
    main()
