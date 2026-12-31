"""Coverage-aware and rank-robust reanalysis of v6.38 UCT policy maps.

This is a deterministic reanalysis of the v6.38 replay, not a new replication.
"""
from __future__ import annotations
import itertools, json
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.stats import kendalltau, pearsonr, spearmanr, rankdata

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "results/dev/uct_policy_observability_audit_v6_38.json"
OUTPUT = ROOT / "results/dev/uct_coverage_robust_association_audit_v6_39.json"
BOOTSTRAPS = 5000
RNG_SEED = 6392026


def _corr_rows(a, b):
    ac = a - a.mean(axis=1, keepdims=True)
    bc = b - b.mean(axis=1, keepdims=True)
    den = np.sqrt((ac * ac).sum(axis=1) * (bc * bc).sum(axis=1))
    return np.divide((ac * bc).sum(axis=1), den, out=np.full(len(den), np.nan), where=den > 0)


def corr_stats(x, y, method, rng, n_boot=BOOTSTRAPS):
    x, y = np.asarray(x, float), np.asarray(y, float)
    if np.ptp(x) == 0 or np.ptp(y) == 0:
        return {"estimate": None, "bootstrap_95_interval": None,
                "valid_bootstrap_draws": 0, "requested_bootstrap_draws": 0,
                "interval_note": "Undefined because one variable is constant."}
    if method == "pearson":
        xx, yy = x, y
        point = float(pearsonr(x, y).statistic)
    elif method == "spearman":
        xx, yy = rankdata(x), rankdata(y)
        point = float(spearmanr(x, y).statistic)
    elif method == "kendall":
        point = float(kendalltau(x, y).statistic)
        return {"estimate": point, "bootstrap_95_interval": None,
                "valid_bootstrap_draws": 0, "requested_bootstrap_draws": 0,
                "interval_note": "Kendall tau-b point estimate only; Spearman has bootstrap interval."}
    n = len(x)
    idx = rng.integers(0, n, size=(n_boot, n))
    vals = _corr_rows(xx[idx], yy[idx])
    vals = vals[np.isfinite(vals)]
    lo, hi = np.quantile(vals, [0.025, 0.975]).tolist() if len(vals) else [None, None]
    return {"estimate": point, "bootstrap_95_interval": [lo, hi],
            "valid_bootstrap_draws": int(len(vals)), "requested_bootstrap_draws": n_boot}


def main():
    data = json.loads(SOURCE.read_text())
    maps = data["policy_map_records"]
    world_rows = data["world_condition_records"]
    possible_states = {3: 2, 4: 6}
    groups = defaultdict(list)
    candidate_world_rows = defaultdict(list)
    for row in data["candidate_records"]:
        candidate_world_rows[(row["depth"], row["reward_model"], row["world_index"],
                              float(row["exploration"]))].append(row)
    candidate_world_metrics = {}
    for key, rows in candidate_world_rows.items():
        depth, model, world, exploration = key
        possible = possible_states[depth]
        candidate_world_metrics[key] = {
            "mean_actual_search_state_coverage": float(np.mean([r["visited_states"] / possible for r in rows])),
            "mean_fallback_fraction": float(np.mean([r["fallback_fraction"] for r in rows])),
            "minimum_candidate_search_coverage": float(np.min([r["visited_states"] / possible for r in rows])),
            "candidate_runs": len(rows),
        }
    for row in maps:
        key = (row["depth"], row["reward_model"], row["world_index"],
               float(row["exploration"]), tuple(row["leaf_key"]))
        groups[key].append(row)

    per_world = defaultdict(list)
    state_depth_sums = defaultdict(lambda: defaultdict(list))
    coverage_summaries = defaultdict(list)
    for key, rows in groups.items():
        depth, model, world, exploration, leaf = key
        rows = sorted(rows, key=lambda r: r["replicate"])
        expected_reps = 8
        if len(rows) != expected_reps:
            raise ValueError(f"Expected {expected_reps} maps for {key}, got {len(rows)}")
        policies = [r["policy"] for r in rows]
        possible = possible_states[depth]
        if any(len(p) > possible for p in policies):
            raise ValueError(f"Policy map exceeds possible state count: {key}")
        pair_dis, pair_full, pair_jaccard, pair_overlap = [], [], [], []
        depth_dis = defaultdict(list)
        for a, b in itertools.combinations(policies, 2):
            ka, kb = set(a), set(b)
            common, union = ka & kb, ka | kb
            mismatches = [s for s in common if a[s] != b[s]]
            pair_dis.append(len(mismatches) / len(common) if common else np.nan)
            pair_full.append(len(mismatches) / possible)
            pair_jaccard.append(len(common) / len(union) if union else np.nan)
            pair_overlap.append(len(common) / possible)
            for state in common:
                depth_dis[len(state)].append(float(a[state] != b[state]))
        conditional = float(np.nanmean(pair_dis))
        full_universe = float(np.nanmean(pair_full))
        jaccard = float(np.nanmean(pair_jaccard))
        overlap = float(np.nanmean(pair_overlap))
        coverage_summaries[(depth, model, exploration)].append({
            "world": world, "map_coverage_fraction": float(np.mean([len(p)/possible for p in policies])),
            "pairwise_common_state_coverage": overlap, "pairwise_jaccard": jaccard,
            "conditional_common_state_disagreement": conditional,
            "full_universe_disagreement": full_universe,
        })
        for sd, vals in depth_dis.items():
            state_depth_sums[(depth, model, exploration, sd)][world].append(float(np.mean(vals)))
        per_world[(depth, model, world, exploration)].append({
            "conditional_common_state_disagreement": conditional,
            "full_universe_disagreement": full_universe,
            "pairwise_common_state_coverage": overlap,
            "pairwise_jaccard": jaccard,
        })

    # Average over the four candidate leaves before treating a world as one
    # independent statistical unit. Never count candidate leaves as worlds.
    per_world = {
        key: {metric: float(np.mean([row[metric] for row in rows]))
              for metric in rows[0]}
        for key, rows in per_world.items()
    }
    for key, by_world in state_depth_sums.items():
        for world, values in list(by_world.items()):
            by_world[world] = float(np.mean(values))
    for key, rows in list(coverage_summaries.items()):
        by_world = defaultdict(list)
        for row in rows:
            by_world[row["world"]].append(row)
        coverage_summaries[key] = [
            {metric: float(np.mean([r[metric] for r in world_rows]))
             for metric in ("map_coverage_fraction", "pairwise_common_state_coverage",
                            "pairwise_jaccard", "conditional_common_state_disagreement",
                            "full_universe_disagreement")}
            | {"world": world}
            for world, world_rows in sorted(by_world.items())
        ]

    # Join independent-world regret outcomes to coverage-aware disagreement.
    regret = {(r["depth"], r["reward_model"], r["world_index"], float(r["exploration"])):
              float(r["world_mean_regret"]) for r in world_rows}
    results = []
    rng = np.random.default_rng(RNG_SEED)
    for condition in sorted({(k[0], k[1], k[3]) for k in per_world}):
        depth, model, exploration = condition
        worlds = sorted(k[2] for k in per_world if (k[0], k[1], k[3]) == condition)
        x = [regret[(depth, model, w, exploration)] for w in worlds]
        y = [per_world[(depth, model, w, exploration)]["conditional_common_state_disagreement"] for w in worlds]
        z = [per_world[(depth, model, w, exploration)]["full_universe_disagreement"] for w in worlds]
        cov = [per_world[(depth, model, w, exploration)]["pairwise_common_state_coverage"] for w in worlds]
        jac = [per_world[(depth, model, w, exploration)]["pairwise_jaccard"] for w in worlds]
        search_cov = [candidate_world_metrics[(depth, model, w, exploration)]["mean_actual_search_state_coverage"] for w in worlds]
        fallback = [candidate_world_metrics[(depth, model, w, exploration)]["mean_fallback_fraction"] for w in worlds]
        stats = {m: corr_stats(x, y, m, rng) for m in ("pearson", "spearman", "kendall")}
        full_stats = {m: corr_stats(x, z, m, rng) for m in ("pearson", "spearman")}
        cov_stats = {m: corr_stats(x, cov, m, rng) for m in ("pearson", "spearman")}
        results.append({
            "depth": depth, "reward_model": model, "exploration": exploration,
            "worlds": len(worlds), "regret_vs_conditional_disagreement": stats,
            "regret_vs_full_universe_disagreement": full_stats,
            "regret_vs_common_state_coverage": cov_stats,
            "regret_vs_actual_search_coverage": {
                m: corr_stats(x, search_cov, m, rng) for m in ("pearson", "spearman")
            },
            "regret_vs_fallback_fraction": {
                m: corr_stats(x, fallback, m, rng) for m in ("pearson", "spearman")
            },
            "mean_actual_search_state_coverage": float(np.mean(search_cov)),
            "mean_fallback_fraction": float(np.mean(fallback)),
            "minimum_candidate_search_coverage_across_worlds": float(np.min([
                candidate_world_metrics[(depth, model, w, exploration)]["minimum_candidate_search_coverage"]
                for w in worlds])),
            "mean_common_state_coverage": float(np.mean(cov)),
            "mean_pairwise_jaccard": float(np.mean(jac)),
            "mean_conditional_disagreement": float(np.mean(y)),
            "mean_full_universe_disagreement": float(np.mean(z)),
        })

    state_depth_results = []
    for key, vals_by_world in sorted(state_depth_sums.items()):
        depth, model, exploration, state_len = key
        worlds = sorted(vals_by_world)
        x = [regret[(depth, model, w, exploration)] for w in worlds]
        y = [vals_by_world[w] for w in worlds]
        state_depth_results.append({
            "depth": depth, "reward_model": model, "exploration": exploration,
            "state_key_length": state_len, "worlds": len(worlds),
            "regret_vs_state_level_disagreement": {
                m: corr_stats(x, y, m, rng) for m in ("pearson", "spearman")
            },
            "mean_state_level_disagreement": float(np.mean(y)),
        })

    coverage_results = []
    for key, rows in sorted(coverage_summaries.items()):
        depth, model, exploration = key
        coverage_results.append({
            "depth": depth, "reward_model": model, "exploration": exploration,
            "worlds": len(rows),
            "mean_map_coverage_fraction": float(np.mean([r["map_coverage_fraction"] for r in rows])),
            "mean_pairwise_common_state_coverage": float(np.mean([r["pairwise_common_state_coverage"] for r in rows])),
            "mean_pairwise_jaccard": float(np.mean([r["pairwise_jaccard"] for r in rows])),
            "min_pairwise_common_state_coverage": float(np.min([r["pairwise_common_state_coverage"] for r in rows])),
        })

    out = {
        "experiment": "AETHER v6.39 coverage-aware and robust association audit",
        "classification": "development reanalysis of v6.38 deterministic replay; not independent replication or confirmatory evidence",
        "source": "results/dev/uct_policy_observability_audit_v6_38.json",
        "design": {
            "worlds_per_cell": 48, "search_replicates_per_world": 8,
            "bootstrap_draws": BOOTSTRAPS, "bootstrap_unit": "independent worlds",
            "bootstrap_seed": RNG_SEED, "exploration_grid_frozen": [0.5, float(np.sqrt(2)), 2.0],
            "coverage_denominator": "complete binary decision-state universe in each candidate subtree: 2 states at depth 3, 6 at depth 4",
            "disagreement_metrics": [
                "conditional common-state disagreement",
                "full-universe disagreement: mismatches divided by all possible states",
                "pairwise common-state coverage",
                "pairwise Jaccard coverage"
            ],
            "rank_metrics": ["Spearman rho", "Kendall tau-b"],
            "caveats": "Percentile bootstrap intervals are descriptive and unadjusted; rank correlations are non-causal; replay reuses v6.38/v6.37 seeds. Policy maps include explicit fallback actions and do not preserve per-state visited masks; actual visit coverage is therefore analyzed from aggregate candidate diagnostics, not used to filter state-level disagreement."
        },
        "coverage_results": coverage_results,
        "association_results": results,
        "state_depth_results": state_depth_results,
    }
    OUTPUT.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    print(json.dumps({
        "output": str(OUTPUT), "coverage_cells": len(coverage_results),
        "association_cells": len(results), "state_depth_cells": len(state_depth_results),
        "policy_maps_reused": len(maps), "bootstrap_draws_per_association": BOOTSTRAPS
    }, indent=2))


if __name__ == "__main__":
    main()
