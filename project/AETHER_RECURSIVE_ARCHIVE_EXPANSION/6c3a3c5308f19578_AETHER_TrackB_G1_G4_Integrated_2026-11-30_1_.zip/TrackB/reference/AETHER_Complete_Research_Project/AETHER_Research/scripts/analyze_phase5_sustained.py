"""Reproducibly aggregate P5 development-only fixed-budget and wall-clock chunks."""
from __future__ import annotations
import hashlib, json, subprocess
from pathlib import Path
import numpy as np
from scipy.stats import t
from triage.experiments.run_phase5_allocator_validation import (
    METHODS, ALLOCATION_BASELINES, summarize_records, _paired_statistics,
)
from triage.experiments.run_phase5_equal_wallclock import METHODS as WALLCLOCK_METHODS

ROOT = Path(__file__).resolve().parents[1]
PHASE5 = ROOT / "results" / "phase5"
DEV_DIR = PHASE5 / "dev_chunks_final"
WALL_DIR = PHASE5 / "wallclock_chunks"
EXPECTED_DEV_COUNTS = {
    4: {m: 30 for m in METHODS},
    16: {m: 30 for m in METHODS},
    64: {"global_think_heap": 117, "equal_split": 117,
         "entropy_proportional": 32, "per_agent_adaptive_equal_share": 32,
         "round_robin": 32},
    256: {m: 40 for m in METHODS},
}




def verified_prior_snapshot_commit(source_hashes: dict, prior_metadata: dict) -> str:
    """Reuse a post-run snapshot ID only when its complete tracked-source hash map matches."""
    commit = prior_metadata.get("source_snapshot_commit_verified_after_run")
    prior_hashes = prior_metadata.get("source_sha256")
    if (isinstance(commit, str) and commit not in {
            "", "UNAVAILABLE_NO_GIT_METADATA", "UNAVAILABLE_NO_GIT_METADATA_IN_ARCHIVE"
        } and prior_hashes == source_hashes):
        return commit
    return "UNAVAILABLE_NO_GIT_METADATA"


def load_chunks(directory: Path):
    paths = sorted(directory.glob("*.json"))
    if not paths:
        raise RuntimeError(f"No JSON chunks in {directory}")
    chunks = [json.loads(p.read_text(encoding="utf-8")) for p in paths]
    for key in ("source_sha256", "config_sha256", "seed_generation"):
        values = {json.dumps(c["metadata"].get(key), sort_keys=True) for c in chunks}
        if len(values) != 1:
            raise RuntimeError(f"Chunk metadata mismatch for {key}")
    return paths, chunks


def mean_ci(values):
    a = np.asarray(values, dtype=float)
    n = len(a)
    mean = float(a.mean()) if n else None
    if n < 2:
        return {"n": n, "mean": mean, "sd": None, "ci95": None}
    sd = float(a.std(ddof=1))
    half = float(t.ppf(0.975, n - 1) * sd / np.sqrt(n))
    return {"n": n, "mean": mean, "sd": sd,
            "ci95": [mean - half, mean + half]}


def validate_fixed_budget(records):
    keys = set()
    for r in records:
        key = (r["N"], r["seed"], r["method"])
        if key in keys:
            raise RuntimeError(f"Duplicate fixed-budget record: {key}")
        keys.add(key)
        if r["decision_epochs"] != 30 or not r["exact_simulation_budget"]:
            raise RuntimeError(f"Fixed-budget validation failed: {key}")
    for n, expected in EXPECTED_DEV_COUNTS.items():
        by_method = {}
        for method, count in expected.items():
            seeds = {r["seed"] for r in records if r["N"] == n and r["method"] == method}
            if len(seeds) != count:
                raise RuntimeError(f"N={n} {method}: expected {count} seeds, found {len(seeds)}")
            by_method[method] = seeds
        primary = by_method["global_think_heap"]
        for method in ("equal_split",):
            if by_method[method] != primary:
                raise RuntimeError(f"N={n}: primary pair seed mismatch for {method}")
        for method in ("entropy_proportional", "per_agent_adaptive_equal_share", "round_robin"):
            if not by_method[method].issubset(primary):
                raise RuntimeError(f"N={n}: secondary baseline {method} is not a paired subset")
    expected_total = sum(sum(v.values()) for v in EXPECTED_DEV_COUNTS.values())
    if len(records) != expected_total:
        raise RuntimeError(f"Expected {expected_total} fixed-budget records, got {len(records)}")


def validate_wallclock(records):
    keys = set()
    for r in records:
        key = (r["N"], r["seed"], r["method"])
        if key in keys:
            raise RuntimeError(f"Duplicate wall-clock record: {key}")
        keys.add(key)
    for n in (4, 16, 64, 256):
        by = {m: {r["seed"] for r in records if r["N"] == n and r["method"] == m}
              for m in WALLCLOCK_METHODS}
        if any(len(v) != 30 for v in by.values()) or len(set(map(frozenset, by.values()))) != 1:
            raise RuntimeError(f"N={n}: wall-clock methods must have 30 identical paired seeds")
    if len(records) != 240:
        raise RuntimeError(f"Expected 240 wall-clock records, got {len(records)}")


def main():
    ns = (4, 16, 64, 256)
    dev_paths, dev_chunks = load_chunks(DEV_DIR)
    dev_records = [r for c in dev_chunks for r in c["records"]]
    validate_fixed_budget(dev_records)
    summaries, comparisons, precision = summarize_records(dev_records, ns, seed_base=20261128)

    # Exploratory trend diagnostic for H3's "gap grows with N" clause.
    trend_samples = []
    trend_means = []
    for n in ns:
        by = {m: {r["seed"]: r for r in dev_records if r["N"] == n and r["method"] == m}
              for m in ("global_think_heap", "equal_split")}
        common = sorted(set(by["global_think_heap"]) & set(by["equal_split"]))
        benefit = np.asarray([by["equal_split"][seed]["mean_decision_regret"] -
                              by["global_think_heap"][seed]["mean_decision_regret"]
                              for seed in common], dtype=float)
        trend_samples.append(benefit)
        trend_means.append(float(benefit.mean()))
    log_n = np.log2(np.asarray(ns, dtype=float))
    observed_slope = float(np.polyfit(log_n, trend_means, 1)[0])
    rng = np.random.default_rng(20261128)
    bootstrap_slopes = np.empty(20000, dtype=float)
    for i in range(len(bootstrap_slopes)):
        boot_means = [float(rng.choice(values, size=len(values), replace=True).mean())
                      for values in trend_samples]
        bootstrap_slopes[i] = float(np.polyfit(log_n, boot_means, 1)[0])
    h3_trend = {
        "benefit_definition": "equal_split mean regret minus global mean regret; positive favours global",
        "mean_benefit_by_N": {str(n): v for n, v in zip(ns, trend_means)},
        "slope_per_doubling_N": observed_slope,
        "paired_seed_bootstrap_95_ci_for_slope": [float(v) for v in np.quantile(bootstrap_slopes, [0.025, 0.975])],
        "bootstrap_fraction_positive_slope": float(np.mean(bootstrap_slopes > 0)),
        "resampling": "20,000 independent within-N paired-seed bootstrap replicates; exploratory, not preregistered",
    }

    # Add t-based mean CIs and explicitly record the actual n used for each method.
    for n in ns:
        for method in METHODS:
            rs = [r for r in dev_records if r["N"] == n and r["method"] == method]
            s = summaries[str(n)][method]
            s["mean_decision_regret_t_ci95"] = mean_ci([r["mean_decision_regret"] for r in rs])["ci95"]
            s["seed_count"] = len(rs)
        precision[str(n)]["primary_seed_count"] = len({r["seed"] for r in dev_records
            if r["N"] == n and r["method"] == "global_think_heap"})
        precision[str(n)]["precision_target_definition"] = (
            "95% CI half-width <= 10% of the observed paired global-minus-equal-split mean effect"
        )
        precision[str(n)]["status_note"] = (
            "Met on observed paired bootstrap interval" if precision[str(n)]["precision_target_met_at_current_n"]
            else "Not met; pilot-based estimated total seed count remains above observed n"
        )

    dev_metadata = dev_chunks[0]["metadata"].copy()
    seed_lists = {str(n): {m: sorted({r["seed"] for r in dev_records if r["N"] == n and r["method"] == m})
                           for m in METHODS} for n in ns}
    chunk_manifest = [{"file": p.name, "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
                       "record_count": len(c.get("records", [])),
                       "source_sha256": c["metadata"].get("source_sha256"),
                       "config_sha256": c["metadata"].get("config_sha256")}
                      for p, c in zip(dev_paths, dev_chunks)]
    if (ROOT / ".git").is_dir():
        try:
            source_snapshot_commit = subprocess.check_output(
                ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True,
            ).strip()
        except (subprocess.CalledProcessError, FileNotFoundError):
            source_snapshot_commit = "UNAVAILABLE_NO_GIT_METADATA"
    else:
        prior_metadata = {}
        prior_results = PHASE5 / "P5_ALLOCATOR_SUSTAINED_RESULTS.json"
        if prior_results.is_file():
            try:
                prior_metadata = json.loads(prior_results.read_text(encoding="utf-8")).get("metadata", {})
            except (OSError, json.JSONDecodeError):
                prior_metadata = {}
        source_snapshot_commit = verified_prior_snapshot_commit(
            dev_chunks[0]["metadata"].get("source_sha256", {}), prior_metadata,
        )
    dev_metadata.update({
        "source_snapshot_commit_verified_after_run": source_snapshot_commit,
        "chunk_files": [p.name for p in dev_paths],
        "chunk_manifest": chunk_manifest,
        "seed_lists_by_N_and_method": seed_lists,
        "seed_counts_by_N_and_method": {str(n): EXPECTED_DEV_COUNTS[n] for n in ns},
        "decision_epochs_per_run": 30,
        "total_method_runs": len(dev_records),
        "test_seeds_used": False,
        "run_commit_hash_field": "UNAVAILABLE_NO_GIT_METADATA_IN_ARCHIVE",
        "source_provenance": "Per-file SHA-256 source hashes from every run chunk; checked identical across chunks",
    })
    dev_out = {
        "project": "AETHER", "framework": "TRIAGE",
        "phase": "P5 equal-simulation-budget sustained development validation",
        "seed_role": "development_only", "metadata": dev_metadata,
        "config": dev_chunks[0]["config"], "methods": list(METHODS),
        "summaries_by_N": summaries,
        "paired_comparisons_by_N": comparisons,
        "h3_gap_growth_trend": h3_trend,
        "precision_by_N": precision,
        "records": dev_records,
        "agent_diagnostics": [d for c in dev_chunks for d in c.get("agent_diagnostics", [])],
        "interpretation": (
            "All methods use identical total simulation budgets per decision epoch. "
            "Primary global-vs-equal-split comparison uses 30 paired seeds at N=4 and 16, "
            "117 at N=64, and 40 at N=256. Secondary baselines use paired subsets where noted. "
            "Thirty decision epochs per run. Development-only; frozen test seeds untouched."
        ),
    }
    (PHASE5 / "P5_ALLOCATOR_SUSTAINED_RESULTS.json").write_text(
        json.dumps(dev_out, indent=2) + "\n", encoding="utf-8")
    (PHASE5 / "P5_DEV_SEED_MANIFEST.json").write_text(
        json.dumps({"seed_role": "development_only", "test_seeds_used": False,
                    "seed_lists_by_N_and_method": seed_lists,
                    "chunks": chunk_manifest}, indent=2) + "\n", encoding="utf-8")

    wall_paths, wall_chunks = load_chunks(WALL_DIR)
    wall_records = [r for c in wall_chunks for r in c["records"]]
    validate_wallclock(wall_records)
    wall_summaries, wall_comparisons = {}, {}
    for n in ns:
        nkey = str(n); wall_summaries[nkey] = {}
        by = {m: {r["seed"]: r for r in wall_records if r["N"] == n and r["method"] == m}
              for m in WALLCLOCK_METHODS}
        for m in WALLCLOCK_METHODS:
            rs = list(by[m].values())
            wall_summaries[nkey][m] = {
                "runs": len(rs),
                "mean_decision_regret": mean_ci([r["mean_decision_regret"] for r in rs]),
                "decision_epochs_completed": mean_ci([r["decision_epochs_completed"] for r in rs]),
                "active_agent_decisions": mean_ci([r["active_agent_decisions"] for r in rs]),
                "total_simulations": mean_ci([r["total_simulations"] for r in rs]),
                "actual_allocator_wallclock_seconds": mean_ci([r["actual_allocator_wallclock_seconds"] for r in rs]),
                "wallclock_overshoot_seconds": mean_ci([r["wallclock_overshoot_seconds"] for r in rs]),
                "decisions_per_allocator_second": mean_ci([r["decisions_per_allocator_second"] for r in rs]),
                "simulations_per_allocator_second": mean_ci([r["simulations_per_allocator_second"] for r in rs]),
                "total_reward": mean_ci([r["total_reward"] for r in rs]),
                "reward_per_allocator_second": mean_ci([r["total_reward"] / r["actual_allocator_wallclock_seconds"] for r in rs]),
                "call_latency_median_seconds": mean_ci([r["allocation_call_latency_median_seconds"] for r in rs]),
                "call_latency_p95_seconds": mean_ci([r["allocation_call_latency_p95_seconds"] for r in rs]),
            }
        common = sorted(set(by["global_think_heap"]) & set(by["equal_split"]))
        def diffs(field):
            return [by["global_think_heap"][s][field] - by["equal_split"][s][field] for s in common]
        reward_rate = [
            by["global_think_heap"][s]["total_reward"] / by["global_think_heap"][s]["actual_allocator_wallclock_seconds"] -
            by["equal_split"][s]["total_reward"] / by["equal_split"][s]["actual_allocator_wallclock_seconds"]
            for s in common]
        wall_comparisons[nkey] = {
            "paired_global_minus_equal_split_mean_decision_regret": _paired_statistics(diffs("mean_decision_regret"), 10000+n),
            "paired_global_minus_equal_split_decision_epochs": _paired_statistics(diffs("decision_epochs_completed"), 20000+n),
            "paired_global_minus_equal_split_total_simulations": _paired_statistics(diffs("total_simulations"), 30000+n),
            "paired_global_minus_equal_split_reward_per_second": _paired_statistics(reward_rate, 40000+n),
            "interpretation_note": (
                "Equal allocator-compute time, not equal simulations. Mean regret is per completed "
                "decision. Throughput metrics are separate. Cumulative regret per second is descriptive only."
            ),
        }
    wall_chunk_manifest = [{"file": p.name, "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
                            "record_count": len(c.get("records", [])),
                            "source_sha256": c["metadata"].get("source_sha256"),
                            "config_sha256": c["metadata"].get("config_sha256")}
                           for p, c in zip(wall_paths, wall_chunks)]
    wall_seed_lists = {str(n): {m: sorted({r["seed"] for r in wall_records if r["N"] == n and r["method"] == m})
                                for m in WALLCLOCK_METHODS} for n in ns}
    wall_meta = wall_chunks[0]["metadata"].copy()
    wall_meta.update({"source_snapshot_commit_verified_after_run": source_snapshot_commit,
                      "chunk_files": [p.name for p in wall_paths],
                      "chunk_manifest": wall_chunk_manifest,
                      "seed_lists_by_N_and_method": wall_seed_lists,
                      "n_seeds_per_N": 30,
                      "total_method_runs": len(wall_records), "test_seeds_used": False})
    (PHASE5 / "P5_WALLCLOCK_SEED_MANIFEST.json").write_text(
        json.dumps({"seed_role": "development_only", "test_seeds_used": False,
                    "seed_lists_by_N_and_method": wall_seed_lists,
                    "chunks": wall_chunk_manifest}, indent=2) + "\n", encoding="utf-8")
    wall_out = {
        "project": "AETHER", "framework": "TRIAGE",
        "phase": "P5 equal-allocator-compute-wall-clock development comparison",
        "seed_role": "development_only", "metadata": wall_meta,
        "config": wall_chunks[0]["config"], "wallclock_seconds_per_run_target": 1.0,
        "timed_region": "allocator call only; environment stepping and logging excluded",
        "methods": list(WALLCLOCK_METHODS), "summaries_by_N": wall_summaries,
        "paired_comparisons_by_N": wall_comparisons, "records": wall_records,
        "interpretation": (
            "Each method receives a 1.0-second allocator-compute target per paired seed and N. "
            "A completed allocation call is not interruptible; actual elapsed time can overshoot. "
            "This experiment is separate from the equal-simulation-budget experiment."
        ),
    }
    (PHASE5 / "P5_EQUAL_WALLCLOCK_RESULTS.json").write_text(
        json.dumps(wall_out, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# P5 sustained allocator validation — development results", "",
        "**Project:** AETHER  ", "**Framework:** TRIAGE  ",
        "**Seed role:** development only  ",
        "**Decision epochs:** 30 per run  ",
        "**Fixed-budget method-runs:** 830  ",
        "**Equal-wall-clock method-runs:** 240", "",
        "Frozen test seeds were not used. The preregistration is not frozen. These are development results, not confirmatory test results.", "",
        "## Equal simulation budget", "",
        "Each method consumes exactly the same total simulation budget over 30 decision epochs: 960, 3,840, 15,360, and 61,440 simulations for N=4, 16, 64, and 256 respectively.",
        "The primary global-vs-equal-split comparison uses 30, 30, 117, and 40 paired development seeds for N=4, 16, 64, and 256. Secondary baselines use 30, 30, 32, and 40 paired seeds respectively.", "",
        "| N | Method | n | Mean regret (95% t CI) | Mean allocator time/run (s) | Jain fairness |", "|---:|---|---:|---:|---:|---:|",
    ]
    for n in ns:
        for m, v in summaries[str(n)].items():
            ci = v["mean_decision_regret_t_ci95"]
            lines.append(f"| {n} | {m} | {v['seed_count']} | {v['mean_decision_regret']:.5f} [{ci[0]:.5f}, {ci[1]:.5f}] | {v['mean_wallclock_seconds']:.3f} | {v['mean_jain_simulation_fairness']:.3f} |")
    lines += ["", "### Paired global-minus-baseline effects", "",
              "Negative differences favour global allocation. Intervals are paired bootstrap 95% CIs; p-values are Wilcoxon signed-rank and Holm-adjusted across the reported N × baseline family.", "",
              "| N | Baseline | n paired | Difference | Paired bootstrap 95% CI | Cohen's dz | Wilcoxon p | Holm p |", "|---:|---|---:|---:|---:|---:|---:|---:|"]
    for n in ns:
        for b, v in comparisons[str(n)].items():
            ci = v["paired_bootstrap_95_ci"]
            lines.append(f"| {n} | {b} | {v['paired_runs']} | {v['mean_difference_global_minus_baseline']:.5f} | [{ci[0]:.5f}, {ci[1]:.5f}] | {v['cohens_dz_paired']:.3f} | {v['wilcoxon_signed_rank_p']:.4g} | {v.get('holm_adjusted_p_across_all_N_and_baselines', float('nan')):.4g} |")
    lines += ["", "### Pilot-based precision", "",
              "The plan's target is a 95% CI half-width no larger than 10% of the effect of interest. This run's planning estimate operationalises effect of interest as the observed paired global-minus-equal-split mean; where that estimate is near zero, the relative target becomes ill-conditioned and can imply an impractically large sample.", "",
              "| N | Primary paired seeds | Estimated total seeds | Target met? |", "|---:|---:|---:|---|"]
    for n in ns:
        p = precision[str(n)]
        req = p["required_total_seeds_estimated_from_observed_paired_sd"]
        lines.append(f"| {n} | {p['primary_seed_count']} | {req} | {'yes' if p['precision_target_met_at_current_n'] else 'no'} |")
    lines += ["", "N=4 and N=16 do not meet the relative precision target: pilot estimates are very large because their observed paired effects are small compared with paired variability. We did not silently treat 30 seeds as sufficient. A fixed practical sample cap or a pre-specified absolute effect margin would require a protocol decision before further sampling.", "",
              "## N=64 adaptive-baseline investigation", "",
              f"At N=64, global minus per-agent adaptive regret is {comparisons['64']['per_agent_adaptive_equal_share']['mean_difference_global_minus_baseline']:.5f} over {comparisons['64']['per_agent_adaptive_equal_share']['paired_runs']} paired seeds (95% paired bootstrap CI {comparisons['64']['per_agent_adaptive_equal_share']['paired_bootstrap_95_ci'][0]:.5f} to {comparisons['64']['per_agent_adaptive_equal_share']['paired_bootstrap_95_ci'][1]:.5f}; Cohen's dz {comparisons['64']['per_agent_adaptive_equal_share']['cohens_dz_paired']:.3f}; Wilcoxon p {comparisons['64']['per_agent_adaptive_equal_share']['wilcoxon_signed_rank_p']:.4g}). The interval includes zero: the observed small adaptive advantage is not reliable evidence of a difference.",
              f"Mean Jain simulation fairness is {summaries['64']['global_think_heap']['mean_jain_simulation_fairness']:.3f} for global and {summaries['64']['per_agent_adaptive_equal_share']['mean_jain_simulation_fairness']:.3f} for per-agent adaptive. The fairness pattern is consistent with more even coverage by the adaptive baseline, but does not establish that fairness caused its small regret difference.", "",
              "## Equal allocator-compute wall-clock", "",
              "This is a separate 1.0-second-per-run allocator-call experiment. Environment stepping and logging are excluded. Calls are not interruptible, so actual time may overshoot the target. Faster methods complete more decision epochs and simulations within the same target window.", "",
              "| N | Method | Mean regret/decision (95% t CI) | Mean epochs | Mean simulations | Mean allocator seconds | Decisions/s |", "|---:|---|---:|---:|---:|---:|---:|"]
    for n in ns:
        for m, v in wall_summaries[str(n)].items():
            ci = v['mean_decision_regret']['ci95']
            lines.append(f"| {n} | {m} | {v['mean_decision_regret']['mean']:.5f} [{ci[0]:.5f}, {ci[1]:.5f}] | {v['decision_epochs_completed']['mean']:.2f} | {v['total_simulations']['mean']:.1f} | {v['actual_allocator_wallclock_seconds']['mean']:.3f} | {v['decisions_per_allocator_second']['mean']:.1f} |")
    lines += ["", "### Paired equal-wall-clock effects", "",
              "| N | Measure | Global minus equal split | Paired bootstrap 95% CI | Cohen's dz | Wilcoxon p |", "|---:|---|---:|---:|---:|---:|"]
    for n in ns:
        c = wall_comparisons[str(n)]
        for key, label in (("paired_global_minus_equal_split_mean_decision_regret", "Mean regret/decision"),
                           ("paired_global_minus_equal_split_decision_epochs", "Completed epochs"),
                           ("paired_global_minus_equal_split_total_simulations", "Total simulations")):
            v = c[key]; ci = v["paired_bootstrap_95_ci"]
            lines.append(f"| {n} | {label} | {v['mean_difference_global_minus_baseline']:.5f} | [{ci[0]:.5f}, {ci[1]:.5f}] | {v['cohens_dz_paired']:.3f} | {v['wilcoxon_signed_rank_p']:.4g} |")
    lines += ["", "## Engineering and interpretation", "",
              "- Budget-constrained global allocation spends every available full batch; cost-penalised mode retains the λ stop rule.",
              "- Deadline misses were zero in sustained fixed-budget runs; forced fallback paths are covered by unit tests.",
              "- Profiling after optimisation: median allocator call approximately 0.1189 s at N=64 and 0.4564 s at N=256; compare with the earlier profiling snapshot cautiously because the revised code refreshes CRR dynamically.",
              "- Remaining N=256 profile hotspots are repeated decomposition estimation and KG calculations; heap operations are not the dominant cost.",
              f"- H3 trend diagnostic: the point-estimate benefit (equal split minus global) rises from {trend_means[0]:.5f} at N=4 to {trend_means[-1]:.5f} at N=256; estimated slope is {observed_slope:.5f} per doubling of N (paired-seed bootstrap 95% CI {h3_trend['paired_seed_bootstrap_95_ci_for_slope'][0]:.5f} to {h3_trend['paired_seed_bootstrap_95_ci_for_slope'][1]:.5f}). The slope interval includes zero, so growth with N is directional but not statistically established.",
              "- Global allocation does not reliably beat the per-agent adaptive baseline; this remains an important limitation of H3.",
              "- Equal-wall-clock results expose a runtime/throughput trade-off and must not be pooled with equal-simulation results.",
              "- No test-seed, confirmatory, first/novel, or SOTA claim is made.", "",
              "## Reproduction", "",
              "Run `python scripts/analyze_phase5_sustained.py` from the repository root to regenerate the aggregate JSON and this report from the immutable development and wall-clock chunk files.", ""]
    (PHASE5 / "PHASE5_SUSTAINED_VALIDATION_REPORT.md").write_text("\n".join(lines), encoding="utf-8")

if __name__ == "__main__":
    main()
