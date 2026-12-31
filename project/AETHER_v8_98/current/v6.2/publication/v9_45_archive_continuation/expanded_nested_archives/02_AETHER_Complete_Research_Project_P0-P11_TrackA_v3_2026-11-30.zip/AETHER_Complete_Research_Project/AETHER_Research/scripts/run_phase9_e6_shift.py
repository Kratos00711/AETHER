"""P9 E6 confirmatory shift-handling study with seed-cluster recovery CIs."""
from __future__ import annotations
import hashlib, json, os, platform, sys
from pathlib import Path
import numpy as np
from scipy.stats import wilcoxon
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))
from scripts.run_phase7_shift_validation import simulate_one, summarize, shift_events


def _seed(root: int, scenario_i: int, rep: int) -> int:
    return int(np.random.SeedSequence([root, scenario_i, rep]).generate_state(1)[0])


def _cluster_bootstrap_event_metrics(subset: list[dict], method: str, reps: int, seed: int) -> dict:
    by_seed = {r["seed"]: r for r in subset}
    seeds = sorted(by_seed)
    rng = np.random.default_rng(seed)
    values = {"recovered_fraction": [], "no_degradation_fraction": [],
              "not_recovered_fraction": [], "median_recovery_delay": [],
              "bocpd_detection_fraction": [], "mean_detection_delay": []}
    def calc(sample_seeds):
        events = [e for s in sample_seeds for e in by_seed[int(s)]["events"]]
        recovered = [e for e in events if e["recovery_status"] == "recovered"]
        no_deg = sum(e["recovery_status"] == "no_degradation" for e in events)
        not_rec = sum(e["recovery_status"] == "not_recovered_within_horizon" for e in events)
        detected = [e["bocpd_detection_delay_ticks"] for e in events
                    if e["bocpd_detection_delay_ticks"] is not None]
        return {
            "recovered_fraction": len(recovered)/max(1,len(events)),
            "no_degradation_fraction": no_deg/max(1,len(events)),
            "not_recovered_fraction": not_rec/max(1,len(events)),
            "median_recovery_delay": float(np.median([e["recovery_delay_ticks"] for e in recovered])) if recovered else np.nan,
            "bocpd_detection_fraction": len(detected)/max(1,len(events)),
            "mean_detection_delay": float(np.mean(detected)) if detected else np.nan,
        }
    point = calc(seeds)
    for _ in range(reps):
        sample = rng.choice(seeds, size=len(seeds), replace=True)
        result = calc(sample)
        for key in values:
            values[key].append(result[key])
    if method != "bocpd_hazard_1_over_40":
        values.pop("bocpd_detection_fraction")
        values.pop("mean_detection_delay")
        point.pop("bocpd_detection_fraction")
        point.pop("mean_detection_delay")
    ci = {}
    for key, samples in values.items():
        finite = np.asarray(samples, dtype=float)
        finite = finite[np.isfinite(finite)]
        ci[key] = [float(x) for x in np.quantile(finite, [0.025,0.975])] if len(finite) else None
    return {"point_estimates": {k: (None if not np.isfinite(v) else float(v)) for k,v in point.items()},
            "seed_cluster_bootstrap_95_ci": ci, "seed_clusters": len(seeds),
            "events_per_seed": len(subset[0]["events"]) if subset else 0}


def run(config_path: str = "configs/phase9/e6_shift.json") -> dict:
    cfg = json.loads((ROOT/config_path).read_text(encoding="utf-8"))
    rows = []
    seed_manifest = {}
    scenarios = list(cfg["scenarios"])
    for si, scenario in enumerate(scenarios):
        seeds = [_seed(int(cfg["seed_root"]), si, rep) for rep in range(int(cfg["n_seeds_per_regime"]))]
        seed_manifest[scenario] = seeds
        for seed in seeds:
            for method in cfg["methods"]:
                rows.append(simulate_one(scenario, method, seed, cfg, keep_series=True))
    aggregates = summarize(rows, cfg)
    recovery = {}
    for si, scenario in enumerate(scenarios):
        recovery[scenario] = {}
        for mi, method in enumerate(cfg["methods"]):
            subset = [r for r in rows if r["scenario"] == scenario and r["method"] == method]
            recovery[scenario][method] = _cluster_bootstrap_event_metrics(
                subset, method, int(cfg["statistics"]["bootstrap_replicates"]),
                int(cfg["statistics"]["bootstrap_seed"])+si*100+mi)
    # Pre-registered family: each forgetting/BOCPD method vs no-forgetting,
    # separately by regime; oracle reset is descriptive and excluded from tests.
    comparisons = []
    for si, scenario in enumerate(scenarios):
        by_seed = {(r["method"], r["seed"]): r for r in rows if r["scenario"] == scenario}
        for method in cfg["methods"]:
            if method in ("no_forgetting", "oracle_known_shift_reset"):
                continue
            diffs = np.asarray([by_seed[(method,s)]["cumulative_normalized_regret"] -
                                by_seed[("no_forgetting",s)]["cumulative_normalized_regret"]
                                for s in seed_manifest[scenario]], dtype=float)
            p = float(wilcoxon(diffs).pvalue) if np.any(diffs != 0) else 1.0
            comparisons.append({"scenario": scenario, "method": method,
                "n_pairs": len(diffs), "mean_paired_delta_vs_no_forgetting": float(diffs.mean()),
                "wilcoxon_p": p})
    ordered = sorted(range(len(comparisons)), key=lambda i: comparisons[i]["wilcoxon_p"])
    running = 0.0
    for rank, idx in enumerate(ordered):
        adj = min(1.0, (len(ordered)-rank)*comparisons[idx]["wilcoxon_p"])
        running = max(running, adj)
        comparisons[idx]["holm_adjusted_p"] = running
    result = {
        "run_id": cfg["run_id"], "phase": "P9-E6", "commit_hash": os.environ.get("AETHER_GIT_COMMIT"), "seed_role": str(cfg.get("seed_role", "development_only")),
        "master_plan_sha256": cfg["master_plan_sha256"],
        "config_path": config_path,
        "config_sha256": hashlib.sha256((ROOT/config_path).read_bytes()).hexdigest(),
        "source_sha256": {p: hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in cfg["source_files"]},
        "python": platform.python_version(), "design": cfg,
        "seed_manifest": seed_manifest, "aggregates": aggregates,
        "recovery_inference": recovery, "paired_method_comparisons": comparisons,
        "raw_records": rows,
        "interpretation": "Confirmatory synthetic Arena-N shift evidence. Recovery uncertainty is clustered by seed; gradual-onset delay is not directly comparable to abrupt shift delay. Oracle-known-shift reset is a privileged-information diagnostic, not a theoretical bound.",
    }
    return result


def main() -> None:
    result = run()
    out = ROOT/"results/phase9/E6_SHIFT_CONFIRMATORY_RESULTS.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if k != "raw_records"}, indent=2))

if __name__ == "__main__":
    main()
