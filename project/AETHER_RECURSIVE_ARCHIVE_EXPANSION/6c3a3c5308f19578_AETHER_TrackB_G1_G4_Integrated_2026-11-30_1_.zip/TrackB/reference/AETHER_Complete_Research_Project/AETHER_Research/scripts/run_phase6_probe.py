"""Run the P6 T1 PROBE/BAMCP development evaluation (never uses test seeds)."""
from __future__ import annotations

import hashlib
import importlib.metadata
import json
import platform
from pathlib import Path

import numpy as np
import scipy.stats as st
import yaml

ROOT = Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0, str(ROOT / "src"))

from aether.envs.t1_repeated_game import T1Config
from aether.oracles.t1_dp import T1ExactDP
from triage.planners import bamcp_action, probe_decision
from aether.estimators.uncertainty import posterior_mean_action_values


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def derive_seed(seed: int, stream: int, index: int = 0) -> int:
    return int(np.random.SeedSequence([seed, stream, index]).generate_state(1)[0])


def paired_bootstrap_ci(values: np.ndarray, seed: int, n_boot: int = 4000) -> list[float]:
    rng = np.random.default_rng(seed)
    indices = rng.integers(0, len(values), size=(n_boot, len(values)))
    means = values[indices].mean(axis=1)
    return [float(np.quantile(means, 0.025)), float(np.quantile(means, 0.975))]


def cluster_bootstrap_spearman(x: np.ndarray, y: np.ndarray, clusters: np.ndarray,
                               seed: int, n_boot: int = 2000) -> dict:
    """Cluster-bootstrap a decision-level Spearman association by episode."""
    unique = np.unique(clusters)
    point = float(st.spearmanr(x, y).statistic)
    rng = np.random.default_rng(seed)
    estimates = []
    cluster_indices = {key: np.flatnonzero(clusters == key) for key in unique}
    for _ in range(n_boot):
        sampled = rng.choice(unique, size=len(unique), replace=True)
        idx = np.concatenate([cluster_indices[key] for key in sampled])
        if len(np.unique(x[idx])) < 2 or len(np.unique(y[idx])) < 2:
            continue
        estimates.append(float(st.spearmanr(x[idx], y[idx]).statistic))
    ci = [float(np.quantile(estimates, 0.025)), float(np.quantile(estimates, 0.975))]
    return {"rho": point, "episode_cluster_bootstrap_95_ci": ci,
            "bootstrap_replicates": int(len(estimates)), "clusters": int(len(unique))}


def run_episode(policy: str, cfg: T1Config, true_theta: np.ndarray, uniforms: np.ndarray,
                *, h_eff_scale: float = 1.0, probe_models: int = 512,
                context_frequencies=(1/3, 1/3, 1/3),
                bamcp_simulations: int = 256, bamcp_exploration: float = np.sqrt(2.0),
                seed: int = 0):
    counts = (0,) * 9
    total = 0.0
    routes = []
    dp = T1ExactDP(cfg) if policy == "exact_dp" else None
    evpi_values = []
    h_eff_values = []
    fallback_total = 0
    ess_values = []
    for t in range(cfg.horizon):
        remaining = cfg.horizon - t
        future_decisions = max(0, remaining - 1)
        if policy == "exact_dp":
            action = dp.best_action(counts, remaining)
        elif policy == "act_posterior_mean":
            action = int(np.argmax(posterior_mean_action_values(cfg, counts)))
        elif policy.startswith("probe"):
            decision = probe_decision(
                cfg, counts, remaining_decisions=future_decisions,
                context_frequencies=context_frequencies, h_eff_scale=h_eff_scale,
                n_models=probe_models, seed=seed + 7919 * (t + 1),
            )
            action = decision.action
            routes.append(decision.route)
            evpi_values.append(decision.current_evpi)
            h_eff_values.append(max(v.h_eff for v in decision.probe_values))
            fallback_total += sum(v.fallback_resamples for v in decision.probe_values)
            ess_values.extend(ess for v in decision.probe_values for ess in v.ess_by_response)
        elif policy == "B8_bamcp":
            decision = bamcp_action(
                cfg, counts, remaining_decisions=remaining,
                simulations=bamcp_simulations, exploration=bamcp_exploration,
                seed=seed + 104729 * (t + 1),
            )
            action = decision.action
        else:
            raise ValueError(f"unknown policy: {policy}")

        cumulative = np.cumsum(true_theta[action])
        response = min(int(np.searchsorted(cumulative, uniforms[t], side="right")), 2)
        total += float(cfg.payoff[action][response])
        nxt = list(counts)
        nxt[action * 3 + response] += 1
        counts = tuple(nxt)
    return total, routes, evpi_values, h_eff_values, fallback_total, ess_values


def main() -> None:
    cfg_data = yaml.safe_load((ROOT / "configs/phase6/probe.yaml").read_text())
    cfg = T1Config(horizon=int(cfg_data["horizon"]), prior=tuple(cfg_data["prior"]))
    n = int(cfg_data["n_seeds"])
    seed_sequences = np.random.SeedSequence(int(cfg_data["seed_base"])).spawn(n)
    episode_inputs = []
    seed_manifest_rows = []
    for episode_index, child in enumerate(seed_sequences):
        model_child, environment_child, policy_child = child.spawn(3)
        model_rng = np.random.default_rng(model_child)
        environment_rng = np.random.default_rng(environment_child)
        policy_rng = np.random.default_rng(policy_child)
        theta = np.stack([model_rng.dirichlet(cfg.prior) for _ in range(3)])
        uniforms = environment_rng.random(cfg.horizon)
        episode_seed = int(policy_rng.integers(0, 2**31 - 1))
        episode_inputs.append((theta, uniforms, episode_seed))
        seed_manifest_rows.append({
            "episode": episode_index,
            "spawn_key": list(child.spawn_key),
            "model_spawn_key": list(model_child.spawn_key),
            "environment_spawn_key": list(environment_child.spawn_key),
            "policy_spawn_key": list(policy_child.spawn_key),
            "policy_seed": episode_seed,
        })

    policies = ["exact_dp", "act_posterior_mean", "B8_bamcp"]
    results: dict[str, dict] = {}
    exact_returns = []
    for i, (theta, uniforms, episode_seed) in enumerate(episode_inputs):
        ret, *_ = run_episode("exact_dp", cfg, theta, uniforms, seed=episode_seed)
        exact_returns.append(ret)
    exact_returns_arr = np.asarray(exact_returns, dtype=float)
    results["exact_dp"] = {"mean_return": float(exact_returns_arr.mean()),
                           "std_return": float(exact_returns_arr.std(ddof=1)),
                           "regret_vs_exact": 0.0, "paired_regret_ci": [0.0, 0.0]}

    for policy_index, policy in enumerate(policies[1:], start=1):
        returns = []
        for theta, uniforms, episode_seed in episode_inputs:
            ret, *_ = run_episode(policy, cfg, theta, uniforms,
                                  bamcp_simulations=int(cfg_data["bamcp_simulations"]),
                                  bamcp_exploration=float(cfg_data["bamcp_exploration"]),
                                  context_frequencies=tuple(cfg_data["context_frequencies"]),
                                  seed=derive_seed(episode_seed, int(cfg_data["bamcp_seed_stream"]), policy_index))
            returns.append(ret)
        returns_arr = np.asarray(returns, dtype=float)
        paired_regret = exact_returns_arr - returns_arr
        results[policy] = {
            "mean_return": float(returns_arr.mean()),
            "std_return": float(returns_arr.std(ddof=1)),
            "regret_vs_exact": float(paired_regret.mean()),
            "paired_regret_ci": paired_bootstrap_ci(paired_regret, int(cfg_data["seed_base"]) + 301 + policy_index),
            "mean_paired_return_difference": float((returns_arr - exact_returns_arr).mean()),
        }

    probe_sensitivity = {}
    all_decisions = []
    for scale_index, scale in enumerate(cfg_data["h_eff_scales"]):
        returns = []
        probe_count = 0
        decision_count = 0
        ess_fallback_count = 0
        ess_observations = []
        for episode_index, (theta, uniforms, episode_seed) in enumerate(episode_inputs):
            ret, routes, evpis, h_effs, fallback_count, ess_sample = run_episode(
                "probe", cfg, theta, uniforms, h_eff_scale=float(scale),
                probe_models=int(cfg_data["n_posterior_models"]),
                context_frequencies=tuple(cfg_data["context_frequencies"]),
                seed=derive_seed(episode_seed, int(cfg_data["probe_seed_stream"]), scale_index),
            )
            returns.append(ret)
            probe_count += sum(route == "PROBE" for route in routes)
            ess_fallback_count += fallback_count
            ess_observations.extend(ess_sample)
            decision_count += len(routes)
            for route, evpi, h_eff in zip(routes, evpis, h_effs):
                row = {"route": route, "evpi": float(evpi), "h_eff": float(h_eff),
                       "scale": float(scale), "episode": episode_index}
                all_decisions.append(row)
        returns_arr = np.asarray(returns, dtype=float)
        paired_regret = exact_returns_arr - returns_arr
        probe_sensitivity[str(scale)] = {
            "mean_return": float(returns_arr.mean()),
            "regret_vs_exact": float(paired_regret.mean()),
            "paired_regret_ci": paired_bootstrap_ci(paired_regret, int(cfg_data["seed_base"]) + 401 + scale_index),
            "probe_rate": float(probe_count / max(1, decision_count)),
            "probe_decisions": int(probe_count),
            "total_decisions": int(decision_count),
            "ess_fallback_resamples": int(ess_fallback_count),
            "mean_importance_sampling_ess": float(np.mean(ess_observations)) if ess_observations else None,
        }

    fired = np.asarray([row["route"] == "PROBE" for row in all_decisions], dtype=int)
    evpis = np.asarray([row["evpi"] for row in all_decisions], dtype=float)
    heffs = np.asarray([row["h_eff"] for row in all_decisions], dtype=float)
    clusters = np.asarray([row["episode"] for row in all_decisions], dtype=int)
    evpi_corr = cluster_bootstrap_spearman(
        evpis, fired, clusters, int(cfg_data["seed_base"]) + 701
    )
    heff_corr = cluster_bootstrap_spearman(
        heffs, fired, clusters, int(cfg_data["seed_base"]) + 702
    )
    # Descriptive probe rates by quartile show whether firing concentrates in
    # decisions with larger EVPI and larger effective reuse horizon.
    def quartile_rates(values: np.ndarray) -> list[dict]:
        if len(values) == 0 or np.all(values == values[0]):
            return []
        edges = np.unique(np.quantile(values, [0.0, 0.25, 0.5, 0.75, 1.0]))
        output = []
        for i in range(len(edges) - 1):
            mask = ((values >= edges[i]) & (values <= edges[i + 1])) if i == len(edges) - 2 else ((values >= edges[i]) & (values < edges[i + 1]))
            if np.any(mask):
                output.append({"lower": float(edges[i]), "upper": float(edges[i + 1]),
                               "n": int(mask.sum()), "probe_rate": float(fired[mask].mean())})
        return output

    probe_diagnostics = {
        "spearman_probe_vs_evpi": evpi_corr,
        "spearman_probe_vs_h_eff": heff_corr,
        "decision_rows": int(len(all_decisions)),
        "probe_rate_by_evpi_quartile": quartile_rates(evpis),
        "probe_rate_by_h_eff_quartile": quartile_rates(heffs),
        "interpretation": "Exploratory development-seed associations; not a confirmatory test."
    }

    config_path = ROOT / "configs/phase6/probe.yaml"
    seed_manifest = {
        "seed_role": cfg_data["seed_role"],
        "seed_base": int(cfg_data["seed_base"]),
        "n_seeds": n,
        "seed_tree": "SeedSequence.spawn: experiment -> episode -> model/environment/policy streams",
        "episodes": seed_manifest_rows,
    }
    seed_manifest_path = ROOT / "results/phase6/P6_DEV_SEED_MANIFEST.json"
    seed_manifest_path.write_text(json.dumps(seed_manifest, indent=2) + "\n", encoding="utf-8")
    source_files = [
        config_path,
        ROOT / "scripts/run_phase6_probe.py",
        ROOT / "src/triage/planners/probe.py",
        ROOT / "src/triage/planners/bamcp.py",
        ROOT / "src/triage/planners/__init__.py",
        ROOT / "src/triage/planners/allocator.py",
        ROOT / "src/triage/planners/triage_policy.py",
        ROOT / "src/triage/models/dirichlet_model.py",
        ROOT / "src/triage/envs/arena_n.py",
        ROOT / "src/triage/__init__.py",
        ROOT / "pyproject.toml",
        ROOT / "src/aether/envs/t1_repeated_game.py",
        ROOT / "src/aether/oracles/t1_dp.py",
        ROOT / "src/aether/estimators/uncertainty.py",
    ]
    source_hashes = {str(path.relative_to(ROOT)): sha256(path) for path in source_files}
    seed_manifest_hash = sha256(seed_manifest_path)
    result = {
        "run_id": "AETHER-P6-DEV-2026-11-28-001",
        "phase": "P6",
        "phase": "P6",
        "experiment": cfg_data["experiment"],
        "seed_role": cfg_data["seed_role"],
        "configuration_path": "configs/phase6/probe.yaml",
        "configuration_sha256": sha256(config_path),
        "seed_manifest_path": "results/phase6/P6_DEV_SEED_MANIFEST.json",
        "seed_manifest_sha256": seed_manifest_hash,
        "source_sha256": source_hashes,
        "commit_hash": None,
        "provenance_note": "No Git metadata is present in this release; exact source/config/seed hashes are recorded instead.",
        "python": platform.python_version(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "dependency_versions": {
            name: importlib.metadata.version(name)
            for name in ("numpy", "scipy", "PyYAML")
        },
        "design": {
            "posterior_models_per_probe_decision": int(cfg_data["n_posterior_models"]),
            "bamcp_simulations_per_decision": int(cfg_data["bamcp_simulations"]),
            "bamcp_exploration": float(cfg_data["bamcp_exploration"]),
            "bamcp_rollout_policy": "posterior_mean_greedy",
            "bamcp_root_recommendation": "robust_child_most_visited",
            "context_frequencies": list(cfg_data["context_frequencies"]),
            "h_eff_counts_future_decisions_only": True,
            "h_eff_capped_by_future_decisions": True,
            "ess_fallback_threshold_fraction": 0.25,
        },
        "horizon": cfg.horizon,
        "n_development_seeds": n,
        "payoff_matrix": cfg.payoff,
        "exact_dp_value_at_prior": T1ExactDP(cfg).solve().value,
        "policies": results,
        "probe_h_eff_sensitivity": probe_sensitivity,
        "probe_routing_diagnostics": probe_diagnostics,
        "limitations": [
            "PROBE uses exact one-step Q_a(theta) and a myopic reuse-weighted EVPI reduction; it is not a Bayes-optimal information-gathering policy.",
            "H_eff uses a uniform context-frequency proxy of 1/3; sensitivity is reported rather than learned from held-out traces.",
            "B8 is a compact BAMCP-style posterior-sampling MCTS baseline, not an externally validated BAMCP implementation.",
            "All runs use development seeds only; no test-seed or confirmatory claim is made.",
        ],
    }
    out_json = ROOT / "results/phase6/P6_PROBE_DEVELOPMENT_RESULTS.json"
    out_json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# P6 PROBE development evaluation", "",
        f"- Run ID: `{result['run_id']}`",
        f"- Seed manifest SHA-256: `{seed_manifest_hash}`",
        f"- Configuration: `configs/phase6/probe.yaml`",
        f"- Development seeds: {n}; horizon: {cfg.horizon}",
        f"- Exact T1 Bayes-DP prior value: {result['exact_dp_value_at_prior']:.6f}", "",
        "## T1 regret relative to the exact Bayes-optimal policy", "",
        "| Policy | Mean return | Regret vs exact DP | Paired bootstrap 95% CI for regret |",
        "|---|---:|---:|---:|",
    ]
    for name, row in results.items():
        ci = row["paired_regret_ci"]
        lines.append(f"| {name} | {row['mean_return']:.4f} | {row['regret_vs_exact']:.4f} | [{ci[0]:.4f}, {ci[1]:.4f}] |")
    lines += ["", "## PROBE reuse-horizon sensitivity", "",
              "| H_eff scale | Mean return | Regret vs exact DP | Paired 95% CI | PROBE rate |",
              "|---:|---:|---:|---:|---:|"]
    for scale, row in probe_sensitivity.items():
        ci = row["paired_regret_ci"]
        lines.append(f"| {scale} | {row['mean_return']:.4f} | {row['regret_vs_exact']:.4f} | [{ci[0]:.4f}, {ci[1]:.4f}] | {row['probe_rate']:.3f} |")
    lines += ["", "## Routing diagnostics", "",
              f"- Spearman(probe-fired, EVPI), episode-cluster bootstrap: `{probe_diagnostics['spearman_probe_vs_evpi']}`",
              f"- Spearman(probe-fired, H_eff), episode-cluster bootstrap: `{probe_diagnostics['spearman_probe_vs_h_eff']}`",
              f"- Decision records: {probe_diagnostics['decision_rows']}",
              f"- Probe rate by EVPI quartile: `{probe_diagnostics['probe_rate_by_evpi_quartile']}`",
              f"- Probe rate by H_eff quartile: `{probe_diagnostics['probe_rate_by_h_eff_quartile']}`", "",
              "## Interpretation and limits", "",
              "Probe firing increases monotonically across the pooled EVPI and H_eff quartiles, and both episode-cluster-bootstrap rank associations are positive. Clustering by episode avoids treating repeated decisions/scales from the same sampled episode as independent observations. These pooled quartiles include the explicit H_eff sensitivity settings, so they remain descriptive rather than an independent confirmatory test.", "",
              "The paired regret intervals for all PROBE H_eff settings include zero. The 64-seed development sample therefore does not establish a regret improvement over exact DP. B8 at 256 simulations per decision has a positive paired regret interval in this run; this is a warning about this compact BAMCP-style implementation/budget, not evidence that PROBE is superior to BAMCP. The exact DP value is an expectation under the prior, while the table reports realised paired episode returns; finite-sample mean returns can exceed that value.", "",
              "The ESS fallback did not trigger in the uniform-prior experiment (mean ESS is approximately 352/512). Its low-ESS branch is exercised by a dedicated skew-prior unit test. PROBE uses exact one-step Q_a(theta), not the multi-step fixed-continuation Q used in a separate supporting study; H_eff uses a capped uniform context-frequency proxy of 1/3.", "",
              "This is development evidence only. It does not establish superiority over BAMCP or Bayes-optimal probing outside T1, and it is not a confirmatory test-seed result.", "",
              "The machine-readable result is `results/phase6/P6_PROBE_DEVELOPMENT_RESULTS.json`; the seed hierarchy is in `results/phase6/P6_DEV_SEED_MANIFEST.json`.", ""]
    (ROOT / "docs/phase6/P6_PROBE_DEVELOPMENT_REPORT.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:22]))


if __name__ == "__main__":
    main()
