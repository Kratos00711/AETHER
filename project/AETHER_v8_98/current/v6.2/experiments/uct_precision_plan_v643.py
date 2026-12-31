"""v6.43 pilot-based precision planning from verified v6.41 run-level records.

This is a design sensitivity analysis, not a power guarantee or confirmatory test.
It resamples independent world clusters and retains all eight dependent run rows.
"""
from __future__ import annotations
import json
from collections import defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "results/dev/uct_within_world_runlevel_audit_v6_41.json"
OUTPUT = ROOT / "results/dev/uct_precision_plan_v6_43.json"
BOOTSTRAPS = 3000
SEED = 6432026
WORLD_GRID = [48, 64, 80, 96, 120, 160]


def corr(x, y):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    if len(x) < 3 or np.std(x) <= 1e-14 or np.std(y) <= 1e-14:
        return None
    return float(np.corrcoef(x, y)[0, 1])


def cluster_projection(records, target_worlds, n_boot=BOOTSTRAPS, seed=SEED):
    grouped = defaultdict(list)
    for row in records:
        grouped[int(row["world_index"])].append(row)
    worlds = sorted(grouped)
    if len(worlds) < 2:
        raise ValueError("At least two independent world clusters are required")
    clusters = []
    for world in worlds:
        rows = grouped[world]
        if len(rows) != 8:
            raise ValueError(f"World {world} has {len(rows)} runs; expected 8")
        x = np.asarray([r["regret_centered"] for r in rows], dtype=float)
        y = np.asarray([r["disagreement_centered"] for r in rows], dtype=float)
        clusters.append((x, y))
    rng = np.random.default_rng(seed + target_worlds)
    estimates = []
    for _ in range(n_boot):
        chosen = rng.integers(0, len(clusters), size=target_worlds)
        x = np.concatenate([clusters[i][0] for i in chosen])
        y = np.concatenate([clusters[i][1] for i in chosen])
        value = corr(x, y)
        if value is not None:
            estimates.append(value)
    if not estimates:
        raise RuntimeError("No valid bootstrap estimates")
    lo, hi = np.quantile(estimates, [0.025, 0.975])
    return {
        "target_worlds": target_worlds,
        "bootstrap_valid_draws": len(estimates),
        "bootstrap_requested_draws": n_boot,
        "projected_ci_95": [float(lo), float(hi)],
        "projected_half_width": float((hi - lo) / 2),
        "fraction_lower_bound_positive": float(np.mean(np.asarray(estimates) > 0)),
    }


def run(source=SOURCE, output=OUTPUT, n_boot=BOOTSTRAPS):
    data = json.loads(Path(source).read_text())
    if data.get("experiment") != "uct_within_world_runlevel_audit_v6_41":
        raise ValueError("Unexpected source experiment; refusing to plan from unverified data")
    records = data["run_level_records"]
    grouped = defaultdict(list)
    for row in records:
        key = (int(row["depth"]), row["reward_model"], float(row["exploration"]))
        grouped[key].append(row)
    cells = []
    for i, (key, rows) in enumerate(sorted(grouped.items())):
        depth, model, exploration = key
        projections = [cluster_projection(rows, n, n_boot=n_boot, seed=SEED + i * 1000)
                       for n in WORLD_GRID]
        cells.append({
            "depth": depth,
            "reward_model": model,
            "exploration": exploration,
            "pilot_worlds": len({r["world_index"] for r in rows}),
            "pilot_runs_per_world": 8,
            "pilot_fixed_effect_r": next(
                x["fixed_effect_pearson_r"] for x in data["condition_results"]
                if x["depth"] == depth and x["reward_model"] == model and x["exploration"] == exploration
            ),
            "projections": projections,
        })
    # Conservative design criterion: all 12 condition cells have projected
    # percentile-bootstrap half-width <= 0.07 at the selected world count.
    selected = None
    for n in WORLD_GRID:
        max_half = max(c["projections"][WORLD_GRID.index(n)]["projected_half_width"] for c in cells)
        if max_half <= 0.07:
            selected = n
            break
    out = {
        "experiment": "uct_precision_plan_v6_43",
        "classification": "pilot-based cluster-resampling precision projection; not a power guarantee; not confirmatory",
        "source": "uct_within_world_runlevel_audit_v6_41.json",
        "source_classification": data["classification"],
        "bootstrap_draws_per_cell_and_target": n_boot,
        "world_grid": WORLD_GRID,
        "precision_target": "projected 95% world-cluster percentile-bootstrap correlation interval half-width <= 0.07 in every one of 12 depth x reward-model x exploration cells",
        "selected_worlds_per_depth_reward_stratum": selected,
        "runs_per_world_per_exploration": 8,
        "exploration_grid_frozen": [0.5, float(np.sqrt(2)), 2.0],
        "paired_world_design": "Within each depth x reward-model stratum, reuse the same independently generated latent worlds across all three frozen exploration coefficients; use independent search RNG streams per world/coefficient/replicate.",
        "projected_total_unique_worlds": (selected * 4) if selected else None,
        "projected_total_uct_runs": (selected * 4 * 3 * 8) if selected else None,
        "projected_total_candidate_records": (selected * 4 * 3 * 8 * 4) if selected else None,
        "cells": cells,
        "limitations": [
            "Projections resample only 48 observed v6.41 world clusters; they assume the pilot cluster distribution is representative.",
            "The source is a deterministic reanalysis of v6.40, not an independent replication.",
            "Eight runs per world are retained to preserve the peer-disagreement definition; dependence among the eight run scores is retained by cluster resampling.",
            "The criterion is precision for association estimates, not power for a causal effect or algorithm superiority.",
            "The projected interval width may be optimistic under heavier tails, distribution shift, or new sources of heterogeneity.",
            "No exploration coefficient is selected; all three remain frozen.",
        ],
    }
    Path(output).write_text(json.dumps(out, indent=2) + "\n")
    return out


if __name__ == "__main__":
    result = run()
    print(json.dumps({
        "selected_worlds_per_depth_reward_stratum": result["selected_worlds_per_depth_reward_stratum"],
        "projected_total_unique_worlds": result["projected_total_unique_worlds"],
        "projected_total_uct_runs": result["projected_total_uct_runs"],
        "projected_total_candidate_records": result["projected_total_candidate_records"],
        "max_half_width_by_world_count": {
            n: max(c["projections"][i]["projected_half_width"] for c in result["cells"])
            for i, n in enumerate(WORLD_GRID)
        },
    }, indent=2))
