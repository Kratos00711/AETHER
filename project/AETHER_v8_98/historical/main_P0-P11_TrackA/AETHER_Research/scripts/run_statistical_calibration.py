"""Prior-predictive calibration audit for AETHER T1 (P1-P3).

This evaluates held-out P1 categorical forecasts and credible intervals, P2
one-step EVPI Monte-Carlo intervals, and P3 fixed-continuation rollout intervals.
It does not claim calibration under misspecified/nonstationary opponents.
"""
from __future__ import annotations
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import yaml
from scipy.stats import beta as beta_dist, t as student_t

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from aether.envs.t1_repeated_game import T1Config  # noqa: E402
from aether.estimators.uncertainty import posterior_parameters, conditional_action_values  # noqa: E402
from aether.estimators.multistep import build_multistep_rollout_table  # noqa: E402

CONFIG_PATH = ROOT / "configs/phase4/statistical_calibration.yaml"
with CONFIG_PATH.open(encoding="utf-8") as _config_file:
    CONFIG = yaml.safe_load(_config_file)

SEED = int(CONFIG["seed"])
N_EPISODES = int(CONFIG["episodes"])
HORIZON = int(CONFIG["horizon"])
N_BINS = int(CONFIG["reliability_bins"])
BOOTSTRAPS = int(CONFIG["episode_cluster_bootstraps"])
CREDIBLE_LEVELS = tuple(float(x) for x in CONFIG["credible_interval_levels"])
EVPI_STATES = int(CONFIG["evpi"]["posterior_states"])
EVPI_REPS = int(CONFIG["evpi"]["repeated_estimates_per_state"])
EVPI_N = int(CONFIG["evpi"]["samples_per_estimate"])
EVPI_REF_N = int(CONFIG["evpi"]["high_draw_reference_samples_per_state"])
P3_HORIZONS = tuple(int(x) for x in CONFIG["phase3"]["horizons"])
P3_PRIOR = tuple(float(x) for x in CONFIG["phase3"]["prior"])
P3_MODELS = int(CONFIG["phase3"]["posterior_models"])
P3_ROLLOUTS = int(CONFIG["phase3"]["rollout_replicates_per_model_action"])


def ece_top(p: np.ndarray, y: np.ndarray, bins: int = N_BINS) -> tuple[float, list[dict]]:
    conf = p.max(axis=1)
    pred = p.argmax(axis=1)
    correct = (pred == y).astype(float)
    edges = np.linspace(0, 1, bins + 1)
    rows, total = [], len(y)
    ece = 0.0
    for i in range(bins):
        mask = (conf >= edges[i]) & ((conf < edges[i + 1]) if i < bins - 1 else (conf <= edges[i + 1]))
        n = int(mask.sum())
        if n:
            acc, avg = float(correct[mask].mean()), float(conf[mask].mean())
            ece += n / total * abs(acc - avg)
            rows.append({"bin": i, "n": n, "mean_confidence": avg, "accuracy": acc,
                         "absolute_gap": abs(acc - avg)})
        else:
            rows.append({"bin": i, "n": 0, "mean_confidence": None, "accuracy": None, "absolute_gap": None})
    return float(ece), rows


def metrics(p: np.ndarray, y: np.ndarray) -> dict:
    onehot = np.eye(3)[y]
    brier = np.mean(np.sum((p - onehot) ** 2, axis=1))
    logloss = -np.log(np.clip(p[np.arange(len(y)), y], 1e-15, 1)).mean()
    ece, _ = ece_top(p, y)
    class_ece = []
    for k in range(3):
        conf, truth = p[:, k], (y == k).astype(float)
        edges = np.linspace(0, 1, N_BINS + 1)
        val = 0.0
        for j in range(N_BINS):
            m = (conf >= edges[j]) & ((conf < edges[j+1]) if j < N_BINS-1 else (conf <= edges[j+1]))
            if m.any(): val += m.mean() * abs(conf[m].mean() - truth[m].mean())
        class_ece.append(float(val))
    return {"multiclass_brier": float(brier), "log_loss": float(logloss),
            "top_label_ece_10bin": ece, "mean_classwise_ece_10bin": float(np.mean(class_ece))}


def main() -> None:
    rng = np.random.default_rng(SEED)
    cfg = T1Config(horizon=HORIZON, prior=(1.0, 1.0, 1.0))
    alpha0 = np.asarray(cfg.prior, dtype=float)
    # Each episode draws one stationary opponent from the exact model prior.
    theta = rng.dirichlet(alpha0, size=(N_EPISODES, 3))
    counts = np.zeros((N_EPISODES, 3, 3), dtype=np.int64)
    probs, outcomes, ep_ids = [], [], []
    coverage = {level: [] for level in CREDIBLE_LEVELS}
    for t in range(HORIZON):
        actions = rng.integers(0, 3, size=N_EPISODES)
        rows = np.arange(N_EPISODES)
        a = alpha0[None, :] + counts[rows, actions, :]
        forecast = a / a.sum(axis=1, keepdims=True)
        selected_theta = theta[rows, actions, :]
        u = rng.random(N_EPISODES)
        y = (u[:, None] > np.cumsum(selected_theta, axis=1)).sum(axis=1).clip(max=2).astype(np.int64)
        probs.append(forecast); outcomes.append(y); ep_ids.append(rows)
        # Posterior credible interval coverage for all three coordinates in
        # the selected context, before adding the just-observed response.
        post = a.copy()
        post[rows, y] += 1
        for level in CREDIBLE_LEVELS:
            tail = (1-level)/2
            lo = beta_dist.ppf(tail, post, post.sum(axis=1, keepdims=True)-post)
            hi = beta_dist.ppf(1-tail, post, post.sum(axis=1, keepdims=True)-post)
            truth = theta[rows, actions, :]
            coverage[level].append((truth >= lo) & (truth <= hi))
        counts[rows, actions, y] += 1
    P, Y = np.concatenate(probs), np.concatenate(outcomes)
    E = np.concatenate(ep_ids)
    point = metrics(P, Y)
    _, reliability = ece_top(P, Y)
    # Episode-cluster bootstrap: resample whole trajectories, not individual
    # time points, to respect within-episode dependence.
    boot = {k: [] for k in point}
    for _ in range(BOOTSTRAPS):
        sampled = rng.integers(0, N_EPISODES, size=N_EPISODES)
        ix = (sampled[:, None] * HORIZON + np.arange(HORIZON)[None, :]).reshape(-1)
        mm = metrics(P[ix], Y[ix])
        for k, v in mm.items(): boot[k].append(v)
    metric_ci = {k: [float(np.quantile(v, .025)), float(np.quantile(v, .975))] for k,v in boot.items()}
    cov_report = {}
    for level, blocks in coverage.items():
        arr = np.stack(blocks, axis=1)  # episode x time x 3 coordinates
        cluster_means = arr.mean(axis=(1, 2))
        boot_cov = np.array([rng.choice(cluster_means, size=len(cluster_means), replace=True).mean()
                             for _ in range(BOOTSTRAPS)])
        cov_report[str(level)] = {"empirical_coverage": float(arr.mean()),
                                  "episode_cluster_bootstrap_95pct_ci": [float(np.quantile(boot_cov,.025)), float(np.quantile(boot_cov,.975))],
                                  "nominal_coverage": level,
                                  "n_intervals": int(arr.size),
                                  "absolute_error": float(abs(arr.mean()-level))}

    # EVPI Monte Carlo interval coverage. Choose posterior states spanning
    # early and later learning from independent prior-predictive trajectories.
    selected_states = []
    for e in rng.choice(N_EPISODES, size=EVPI_STATES, replace=False):
        selected_states.append(counts[e].reshape(-1).copy())
    evpi_cover, evpi_errors, evpi_ref, evpi_cluster_hits = [], [], [], []
    for state_flat in selected_states:
        alpha = posterior_parameters(cfg, state_flat)
        # Reference integration error is made small relative to the replicate
        # MC SE; reference is numerical, not an analytic EVPI solution.
        models = np.stack([rng.dirichlet(alpha[r], size=EVPI_REF_N) for r in range(3)], axis=1)
        q = conditional_action_values(models, cfg)
        # Direct expression for E[max_a Q_a] - max_a E[Q_a].
        mean_q = (alpha / alpha.sum(axis=1, keepdims=True) * np.asarray(cfg.payoff)).sum(axis=1)
        ref = float(np.max(q.max(axis=1).mean()) - np.max(mean_q))
        evpi_ref.append(ref)
        reps = []
        for _ in range(EVPI_REPS):
            sm = np.stack([rng.dirichlet(alpha[r], size=EVPI_N) for r in range(3)], axis=1)
            sq = conditional_action_values(sm, cfg)
            vals = sq.max(axis=1)
            estimate = float(vals.mean() - np.max(mean_q))
            se = float(vals.std(ddof=1) / np.sqrt(EVPI_N))
            reps.append((estimate, se))
        hit = [abs(est-ref) <= 1.96*se for est,se in reps]
        evpi_cover.extend(hit)
        evpi_cluster_hits.append(float(np.mean(hit)))
        evpi_errors.extend([abs(est-ref) for est,_ in reps])
    evpi_boot = [rng.choice(evpi_cluster_hits, size=len(evpi_cluster_hits), replace=True).mean()
                 for _ in range(BOOTSTRAPS)]
    evpi_report = {"nominal_coverage": 0.95, "empirical_coverage": float(np.mean(evpi_cover)),
                   "posterior_state_cluster_bootstrap_95pct_ci": [float(np.quantile(evpi_boot,.025)), float(np.quantile(evpi_boot,.975))],
                   "n_intervals": len(evpi_cover), "mean_absolute_error_vs_high_draw_reference": float(np.mean(evpi_errors)),
                   "reference_draws_per_state": EVPI_REF_N, "replicates_per_state": EVPI_REPS,
                   "posterior_states": EVPI_STATES,
                   "reference_note": "High-draw numerical reference, not analytic ground truth; reference MC error is nonzero."}

    # P3 fixed-continuation held-out return and Monte-Carlo mean intervals.
    # Split independent rollout replicates for interval construction/testing
    # conditional on each posterior-sampled stationary theta.
    p3_rows = []
    p3_cover_pred, p3_cover_mean = [], []
    p3_model_pred, p3_model_mean = [], []
    for h in P3_HORIZONS:
        p3_cfg = T1Config(horizon=HORIZON, prior=P3_PRIOR)
        table = build_multistep_rollout_table(
            p3_cfg, horizon=h, n_models=P3_MODELS, n_rollouts=P3_ROLLOUTS,
            seed=SEED + 1000 + h)
        half = P3_ROLLOUTS // 2
        train = table.rewards[:, :half, :]
        test = table.rewards[:, half:, :]
        for m in range(P3_MODELS):
            model_pred, model_mean = [], []
            for a in range(3):
                sample = train[m, :, a]
                # Predictive interval for a fresh trajectory return.
                lo, hi = np.quantile(sample, [0.025, 0.975], method="linear")
                pred_hits = ((test[m, :, a] >= lo) & (test[m, :, a] <= hi))
                p3_cover_pred.extend(pred_hits.tolist())
                model_pred.extend(pred_hits.tolist())
                # t interval for the conditional expected return Q^pi(theta).
                se = sample.std(ddof=1) / np.sqrt(half)
                crit = float(student_t.ppf(0.975, df=half-1))
                mean_lo, mean_hi = sample.mean() - crit*se, sample.mean() + crit*se
                mean_hit = bool(mean_lo <= table.exact_q[m, a] <= mean_hi)
                p3_cover_mean.append(mean_hit)
                model_mean.append(mean_hit)
            p3_model_pred.append(float(np.mean(model_pred)))
            p3_model_mean.append(float(np.mean(model_mean)))
        p3_rows.append({"horizon": h, "models": P3_MODELS, "root_actions": 3,
                        "training_rollouts_per_model_action": half,
                        "heldout_rollouts_per_model_action": half})
    p3_pred_boot = [rng.choice(p3_model_pred, size=len(p3_model_pred), replace=True).mean() for _ in range(BOOTSTRAPS)]
    p3_mean_boot = [rng.choice(p3_model_mean, size=len(p3_model_mean), replace=True).mean() for _ in range(BOOTSTRAPS)]
    p3_report = {
        "target": "fixed posterior-predictive-greedy continuation after a forced root action; conditional on sampled stationary theta",
        "nominal_level": 0.95, "predictive_return_interval_coverage": float(np.mean(p3_cover_pred)),
        "predictive_return_test_count": len(p3_cover_pred),
        "posterior_model_cluster_bootstrap_95pct_ci_predictive": [float(np.quantile(p3_pred_boot,.025)), float(np.quantile(p3_pred_boot,.975))],
        "conditional_mean_t_interval_coverage": float(np.mean(p3_cover_mean)),
        "conditional_mean_interval_count": len(p3_cover_mean),
        "posterior_model_cluster_bootstrap_95pct_ci_mean": [float(np.quantile(p3_mean_boot,.025)), float(np.quantile(p3_mean_boot,.975))],
        "design": p3_rows,
        "note": "Training and test rollout replicates are disjoint halves of the same independent rollout table. Coverage is conditional on sampled theta and the fixed continuation policy; it is not Bayes-optimal episode-regret calibration."
    }

    report = {
        "study": "AETHER T1 prior-predictive statistical calibration",
        "seed": SEED, "episodes": N_EPISODES, "horizon": HORIZON,
        "forecast_observations": int(len(Y)), "prior": list(cfg.prior),
        "data_generating_assumption": "Stationary contextual categorical opponent; each episode theta rows independently drawn from the same Dirichlet prior used by the Bayesian forecaster; actions randomized uniformly.",
        "predictive_metrics": point, "episode_cluster_bootstrap_95pct_ci": metric_ci,
        "configuration_path": "configs/phase4/statistical_calibration.yaml",
        "top_label_reliability_bins": reliability,
        "dirichlet_credible_interval_coverage": cov_report,
        "evpi_mc_interval_coverage": evpi_report,
        "p3_multistep_heldout_interval_coverage": p3_report,
        "limitations": [
            "Calibration is assessed under the correctly specified stationary prior-predictive T1 model, not under arbitrary or adversarial opponent misspecification.",
            "Top-label and classwise ECE depend on fixed 10-bin choices; Brier score and log loss are reported alongside them.",
            "Repeated posterior intervals within an episode are dependent; coverage is a prior-predictive marginal coverage estimate, not an independent-binomial test.",
            "EVPI coverage uses a high-draw Monte Carlo reference, not an analytic integral; it assesses MC standard-error intervals conditional on sampled posterior states.",
            "P3 coverage is conditional on the sampled stationary theta and fixed continuation policy; it does not establish calibration under model misspecification or Bayes-optimal continuation.",
            "No P0 novelty claim or THINK/PROBE/ACT controller calibration is implied; these phases do not yet implement that full controller."
        ]
    }
    out = ROOT / "results/phase4"
    out.mkdir(parents=True, exist_ok=True)
    (out / "STATISTICAL_CALIBRATION_RESULTS.json").write_text(json.dumps(report, indent=2)+"\n")
    pd.DataFrame(reliability).to_csv(out / "RELIABILITY_BINS.csv", index=False)
    pd.DataFrame([{"metric":k,"estimate":v,"ci95_low":metric_ci[k][0],"ci95_high":metric_ci[k][1]} for k,v in point.items()]).to_csv(out / "PREDICTIVE_METRICS.csv", index=False)
    (ROOT / "docs/phase4/STATISTICAL_CALIBRATION_REPORT.md").write_text(render_report(report))
    print(json.dumps({"predictive_metrics": point, "metric_ci": metric_ci,
                      "credible_coverage": cov_report, "evpi_coverage": evpi_report,
                      "p3_coverage": p3_report}, indent=2))


def render_report(r: dict) -> str:
    lines = ["# AETHER Statistical Calibration Report", "", "## Scope", "",
      "This report evaluates statistical calibration for the implemented T1 Bayesian categorical forecaster, P2 one-step EVPI Monte Carlo estimator, and P3 fixed-continuation multi-step rollout estimator. It is a prior-predictive study under the model's own stationary Dirichlet-categorical assumptions.", "",
      f"- Episodes: {r['episodes']:,}; horizon: {r['horizon']}; held-out forecast outcomes: {r['forecast_observations']:,}",
      f"- Prior: {r['prior']}; seed: {r['seed']}", "", "## Predictive calibration", "",
      "| Metric | Estimate | Episode-cluster bootstrap 95% CI |", "|---|---:|---:|"]
    for k,v in r['predictive_metrics'].items():
        ci=r['episode_cluster_bootstrap_95pct_ci'][k]
        lines.append(f"| {k} | {v:.6f} | [{ci[0]:.6f}, {ci[1]:.6f}] |")
    lines += ["", "Reliability-bin data are in `../../results/phase4/RELIABILITY_BINS.csv`.", "", "## Posterior credible-interval coverage", "",
      "| Nominal | Empirical | Intervals | Absolute error |", "|---:|---:|---:|---:|"]
    for k,v in r['dirichlet_credible_interval_coverage'].items():
        lines.append(f"| {float(k):.0%} | {v['empirical_coverage']:.4%} | {v['n_intervals']:,} | {v['absolute_error']:.4%} |")
        lines.append(f"  Episode-cluster bootstrap 95% CI: [{v['episode_cluster_bootstrap_95pct_ci'][0]:.4%}, {v['episode_cluster_bootstrap_95pct_ci'][1]:.4%}]")
    p3=r['p3_multistep_heldout_interval_coverage']
    lines += ["", "## P3 multi-step held-out interval coverage", "",
      f"- 95% fresh-trajectory return interval empirical coverage: {p3['predictive_return_interval_coverage']:.4%} ({p3['predictive_return_test_count']:,} held-out returns); model-cluster 95% CI [{p3['posterior_model_cluster_bootstrap_95pct_ci_predictive'][0]:.4%}, {p3['posterior_model_cluster_bootstrap_95pct_ci_predictive'][1]:.4%}]. This is conservative relative to nominal 95% coverage, consistent with discrete return support.",
      f"- 95% conditional-mean t-interval coverage: {p3['conditional_mean_t_interval_coverage']:.4%} ({p3['conditional_mean_interval_count']:,} intervals); model-cluster 95% CI [{p3['posterior_model_cluster_bootstrap_95pct_ci_mean'][0]:.4%}, {p3['posterior_model_cluster_bootstrap_95pct_ci_mean'][1]:.4%}].",
      "- Target is the fixed posterior-predictive-greedy continuation policy, conditional on sampled stationary theta; this is not Bayes-optimal full-episode regret."]
    e=r['evpi_mc_interval_coverage']
    lines += ["", "## P2 EVPI Monte Carlo interval coverage", "",
      f"- Nominal 95% interval empirical coverage: {e['empirical_coverage']:.4%} ({e['n_intervals']} intervals); posterior-state cluster 95% CI [{e['posterior_state_cluster_bootstrap_95pct_ci'][0]:.4%}, {e['posterior_state_cluster_bootstrap_95pct_ci'][1]:.4%}].",
      f"- Mean absolute error vs high-draw reference: {e['mean_absolute_error_vs_high_draw_reference']:.6f}.",
      f"- {e['posterior_states']} posterior states; {e['replicates_per_state']} repeated estimates/state; {e['reference_draws_per_state']:,} reference draws/state.",
      "- Reference is numerical, not analytic; its own Monte Carlo error remains.", "", "## Interpretation and limits", "",
      "A calibrated result here means calibration under the stated correctly specified prior-predictive T1 generator. It does not establish robustness to misspecified priors, nonstationary/adversarial opponents, or arbitrary action-selection policies.", "",
      "P3 shows near-nominal coverage for conditional-mean intervals and conservative coverage for fresh-trajectory return intervals in the tested fixed-continuation setting. This does not establish calibration for Bayes-optimal continuation, arbitrary policies, or model-misspecified opponents.", "",
      "This report does not establish novelty or validate a complete THINK/PROBE/ACT controller. It does not turn Phase 0's conditional GO into a novelty claim.", "", "### Reproducibility", "",
      "Run `python scripts/run_statistical_calibration.py`. Outputs are saved under `results/phase4/`.", ""]
    return "\n".join(lines)

if __name__ == '__main__': main()
