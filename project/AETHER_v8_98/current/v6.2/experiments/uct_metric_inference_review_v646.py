"""Internal reproducibility and estimand-sensitivity audit for v6.44/v6.45.

Recomputes the leave-one-run-out disagreement metric from checkpoint policy maps,
then compares it with a stricter common-support metric defined on states visited
by all eight runs for a candidate leaf. This is an internal audit, not external
independent review or confirmatory inference.
"""
from __future__ import annotations
import hashlib, json
from collections import defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CHECKPOINTS = ROOT / "results/dev/uct_v6_44_checkpoints"
SOURCE = ROOT / "results/dev/uct_effort_adjusted_replication_v6_44.json"
OUTPUT = ROOT / "results/dev/uct_metric_inference_review_v6_46.json"
GRID = (0.5, float(np.sqrt(2.0)), 2.0)
DEPTHS = (3, 4)
MODELS = ("correlated_gaussian", "uncorrelated_uniform")
N_RUNS = 8
BOOT = 1000
BOOT_SEED = 6462026


def load_verified():
    manifest = json.loads((CHECKPOINTS / "manifest.json").read_text())
    units = manifest.get("completed_units", {})
    if len(units) != 1152 or manifest.get("expected_units") != 1152:
        raise ValueError("v6.44 checkpoint manifest is incomplete")
    policies, candidates = defaultdict(dict), defaultdict(list)
    for uid, entry in sorted(units.items()):
        path = CHECKPOINTS / entry["path"]
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != entry["sha256"]:
            raise ValueError(f"Checkpoint hash mismatch: {uid}")
        unit = json.loads(raw)
        if unit.get("unit_id") != uid or not unit.get("completed"):
            raise ValueError(f"Checkpoint identity/completion mismatch: {uid}")
        if len(unit["policy_map_records"]) != 32 or len(unit["candidate_records"]) != 32:
            raise ValueError(f"Checkpoint record count mismatch: {uid}")
        for p in unit["policy_map_records"]:
            key = (p["depth"], p["reward_model"], p["world_index"],
                   float(p["exploration"]), tuple(p["leaf_key"]))
            if p["replicate"] in policies[key]:
                raise ValueError(f"Duplicate policy map: {key}, rep={p['replicate']}")
            policies[key][p["replicate"]] = p
        for r in unit["candidate_records"]:
            key = (r["depth"], r["reward_model"], r["world_index"],
                   float(r["exploration"]), r["replicate"])
            candidates[key].append(r)
    if len(policies) != 4608 or len(candidates) != 9216:
        raise ValueError("Aggregate policy/candidate key count mismatch")
    source = json.loads(SOURCE.read_text())
    if source.get("experiment") != "uct_effort_adjusted_replication_v6_44":
        raise ValueError("Unexpected aggregate source experiment")
    if len(source.get("run_level_records", [])) != 9216:
        raise ValueError("Unexpected aggregate run-level record count")
    return manifest, policies, candidates, source


def reconstruct(policies, candidates):
    records = []
    for key, rows in candidates.items():
        d, model, world, c, rep = key
        if len(rows) != 4:
            raise ValueError(f"Expected four candidate records for {key}")
        rows_by_leaf = {tuple(r["leaf_key"]): r for r in rows}
        orig_leaf, strict_leaf, overlap_leaf = [], [], []
        for leaf in sorted(rows_by_leaf):
            peers = policies[(d, model, world, c, leaf)]
            if set(peers) != set(range(N_RUNS)):
                raise ValueError(f"Incomplete peer maps: {(d, model, world, c, leaf)}")
            mine = peers[rep]
            my_policy = mine["policy"]
            my_visited = set(mine["visited_state_keys"])
            all_visited = [set(p["visited_state_keys"]) for p in peers.values()]
            strict_support = set.intersection(*all_visited)
            peer_rates, strict_rates, jaccards = [], [], []
            for peer_id, peer in peers.items():
                if peer_id == rep:
                    continue
                peer_visited = set(peer["visited_state_keys"])
                common = my_visited & peer_visited
                if common:
                    peer_rates.append(sum(my_policy[s] != peer["policy"][s] for s in common) / len(common))
                if strict_support:
                    strict_rates.append(sum(my_policy[s] != peer["policy"][s] for s in strict_support) / len(strict_support))
                union = my_visited | peer_visited
                jaccards.append(len(common) / len(union) if union else 1.0)
            if not peer_rates or len(strict_rates) != N_RUNS - 1:
                raise ValueError("Undefined common-support disagreement")
            orig_leaf.append(float(np.mean(peer_rates)))
            strict_leaf.append(float(np.mean(strict_rates)))
            overlap_leaf.append(float(np.mean(jaccards)))
        records.append({
            "depth": d, "reward_model": model, "world_index": world,
            "exploration": c, "replicate": rep,
            "mean_four_candidate_regret": float(np.mean([r["policy_regret"] for r in rows])),
            "recomputed_original_disagreement": float(np.mean(orig_leaf)),
            "strict_all_eight_common_support_disagreement": float(np.mean(strict_leaf)),
            "mean_pairwise_jaccard_overlap": float(np.mean(overlap_leaf)),
            "tree_nodes_total": float(np.mean([r["tree_nodes_total"] for r in rows])),
            "search_wall_seconds": float(np.mean([r["search_wall_seconds"] for r in rows])),
            "mean_visited_state_fraction": float(np.mean([r["visited_state_fraction"] for r in rows])),
        })
    return records


def fit_within_world(rows, x_name):
    worlds = defaultdict(list)
    for r in rows:
        worlds[r["world_index"]].append(r)
    ys, xs = [], []
    for world, rr in sorted(worlds.items()):
        if len(rr) != N_RUNS:
            raise ValueError(f"World {world}: expected eight runs")
        y = np.array([r["mean_four_candidate_regret"] for r in rr])
        x = np.column_stack([
            [r[x_name] for r in rr],
            [r["tree_nodes_total"] for r in rr],
            [r["search_wall_seconds"] for r in rr],
        ]).astype(float)
        ys.append(y - y.mean())
        xs.append(x - x.mean(axis=0, keepdims=True))
    y = np.concatenate(ys)
    xraw = np.concatenate(xs, axis=0)
    scales = xraw.std(axis=0, ddof=0)
    active = scales >= 1e-12
    if not active[0]:
        raise ValueError("Disagreement has no within-world variation")
    x = xraw[:, active] / scales[active]
    beta, _, rank, _ = np.linalg.lstsq(x, y, rcond=None)
    if rank != x.shape[1]:
        raise ValueError("Rank-deficient within-world design")
    names = [n for n, keep in zip([x_name, "tree_nodes_total", "search_wall_seconds"], active) if keep]
    return float(beta[names.index(x_name)]), scales


def bootstrap_strict(rows, seed):
    worlds = sorted({r["world_index"] for r in rows})
    by_world = {w: [r for r in rows if r["world_index"] == w] for w in worlds}
    # Freeze full-sample standardization scales, matching the primary estimand.
    observed, scales = fit_within_world(rows, "strict_all_eight_common_support_disagreement")
    rng = np.random.default_rng(seed)
    estimates = []
    for _ in range(BOOT):
        sampled = rng.choice(worlds, size=len(worlds), replace=True)
        # Give repeated draws unique cluster IDs so within-cluster centering is preserved.
        boot_rows = []
        for draw_id, w in enumerate(sampled):
            for r in by_world[int(w)]:
                z = dict(r)
                z["world_index"] = draw_id
                boot_rows.append(z)
        est, _ = fit_within_world(boot_rows, "strict_all_eight_common_support_disagreement")
        estimates.append(est)
    lo, hi = np.quantile(estimates, [0.025, 0.975])
    return {"beta": observed, "bootstrap_percentile_95_interval": [float(lo), float(hi)],
            "bootstrap_draws": BOOT, "full_sample_scales": [float(x) for x in scales]}


def main():
    manifest, policies, candidates, source = load_verified()
    records = reconstruct(policies, candidates)
    source_map = {(r["depth"], r["reward_model"], r["world_index"], float(r["exploration"]), r["replicate"]): r
                  for r in source["run_level_records"]}
    max_abs_reconstruction_error = 0.0
    for r in records:
        k = (r["depth"], r["reward_model"], r["world_index"], r["exploration"], r["replicate"])
        old = source_map[k]["leave_one_run_out_common_visited_disagreement"]
        max_abs_reconstruction_error = max(max_abs_reconstruction_error,
                                           abs(r["recomputed_original_disagreement"] - old))
    if max_abs_reconstruction_error > 1e-12:
        raise ValueError(f"Original disagreement metric failed exact reconstruction: {max_abs_reconstruction_error}")
    condition_results = []
    for i, d in enumerate(DEPTHS):
        for j, model in enumerate(MODELS):
            for k, c in enumerate(GRID):
                rows = [r for r in records if r["depth"] == d and r["reward_model"] == model and r["exploration"] == c]
                beta_orig, _ = fit_within_world(rows, "recomputed_original_disagreement")
                strict = bootstrap_strict(rows, BOOT_SEED + i * 10000 + j * 1000 + k * 100)
                # Within-world Pearson associations, descriptive only.
                y, x, overlap_x = [], [], []
                for w in range(96):
                    rr = [r for r in rows if r["world_index"] == w]
                    yy = np.array([r["mean_four_candidate_regret"] for r in rr])
                    xx = np.array([r["strict_all_eight_common_support_disagreement"] for r in rr])
                    oo = np.array([r["mean_pairwise_jaccard_overlap"] for r in rr])
                    y.extend(yy - yy.mean()); x.extend(xx - xx.mean()); overlap_x.extend(oo - oo.mean())
                corr = float(np.corrcoef(x, y)[0, 1])
                condition_results.append({
                    "depth": d, "reward_model": model, "exploration": c,
                    "original_metric_adjusted_beta_recomputed": beta_orig,
                    "strict_common_support_adjusted": strict,
                    "within_world_pearson_regret_strict_disagreement": corr,
                    "within_world_pearson_regret_pairwise_overlap": float(np.corrcoef(overlap_x, y)[0, 1]) if np.std(overlap_x) > 1e-12 else None,
                    "mean_pairwise_jaccard_overlap": float(np.mean([r["mean_pairwise_jaccard_overlap"] for r in rows])),
                    "worlds": 96, "runs_per_world": 8,
                })
    out = {
        "experiment": "uct_metric_inference_internal_review_v6_46",
        "classification": "internal reproducibility and estimand-sensitivity audit; not external independent review, independent replication, or confirmatory analysis",
        "source_experiment": source["experiment"],
        "checkpoint_units_hash_verified": len(manifest["completed_units"]),
        "policy_maps_reconstructed": len(policies) * N_RUNS,
        "run_records_reconstructed": len(records),
        "max_abs_error_reconstructing_v644_disagreement": max_abs_reconstruction_error,
        "alternative_estimand": "for each candidate leaf, restrict every pairwise run comparison to states visited by all eight runs; average pairwise mismatch over this fixed within-world leaf support, then average over four candidate leaves",
        "condition_results": condition_results,
        "review_findings": [
            "The v6.44 leave-one-run-out common-visited disagreement metric is exactly reproducible from hashed checkpoint policy maps.",
            "The strict all-eight-run common-support estimand checks whether pair-specific overlap sets materially drive the association.",
            "Within-world regression and world-cluster bootstrap are internally reproducible, but do not constitute an external independent mathematical review.",
            "The run-level disagreement metric is a peer-relative outlier measure; it is not temporal instability within a run and not a causal mechanism.",
            "Regret and disagreement are both derived from the same extracted policy maps, so their association may partly reflect shared policy geometry.",
            "The 12-condition maxT procedure is implemented in v6.45; this audit does not independently establish its finite-sample error control under model misspecification."
        ],
        "limitations": [
            "The strict common-support analysis conditions on states visited by all eight runs and may exclude difficult-to-reach states.",
            "The analysis reuses v6.44 development data; it is not independent replication.",
            "No causal interpretation, algorithm superiority, or posterior calibration claim is supported.",
            "External human statistical review remains outstanding."
        ]
    }
    OUTPUT.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({"output": str(OUTPUT), "max_reconstruction_error": max_abs_reconstruction_error,
                      "conditions": condition_results}, indent=2))

if __name__ == "__main__":
    main()
