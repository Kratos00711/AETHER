"""v6.49 development-only realized-return audit for v6.44 UCT policies.

Reuses v6.44 latent worlds and frozen policy maps, but evaluates each policy with
new, independent evaluation RNG streams. It is not an independent world
replication and creates no UCT search seeds or confirmatory seed manifest.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np

PKG = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PKG / "src"))

from aether_v6.bandit_tree import sample_bandit_tree
from aether_v6.uct_policy_evaluation import evaluate_fixed_first_action

BOOT = 2000
RNG_SEED = 6492026
EPISODES_DEFAULT = 128
REPS = 8
GRID = (0.5, float(np.sqrt(2.0)), 2.0)
MODELS = ("correlated_gaussian", "uncorrelated_uniform")


def load_v647():
    spec = importlib.util.spec_from_file_location(
        "v647_loader", PKG / "experiments" / "uct_oracle_action_quality_audit_v647.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def evaluation_seed(depth: int, model: str, world: int, leaf_index: int) -> int:
    """Domain-separated evaluation seed; independent of UCT search seeds."""
    model_index = MODELS.index(model)
    return int(
        649_000_000
        + depth * 10_000_000
        + model_index * 1_000_000
        + world * 100
        + leaf_index
    )


def build_peer_disagreement(policy_rows_by_leaf: dict, replicate: int) -> float:
    per_leaf = []
    for leaf, by_rep in policy_rows_by_leaf.items():
        if set(by_rep) != set(range(REPS)):
            raise ValueError(f"leaf {leaf}: expected exactly {REPS} policy maps")
        mine = by_rep[replicate]
        own_policy = mine["policy"]
        own_visited = set(mine["visited_state_keys"])
        peer_scores = []
        for peer_id, peer in by_rep.items():
            if peer_id == replicate:
                continue
            common = own_visited.intersection(peer["visited_state_keys"])
            if not common:
                raise ValueError(f"leaf {leaf}: no common visited states for peer {peer_id}")
            peer_policy = peer["policy"]
            if any(s not in own_policy or s not in peer_policy for s in common):
                raise ValueError(f"leaf {leaf}: policy map missing common state")
            peer_scores.append(
                sum(own_policy[s] != peer_policy[s] for s in common) / len(common)
            )
        per_leaf.append(float(np.mean(peer_scores)))
    if len(per_leaf) != 4:
        raise ValueError(f"expected four candidate leaves, got {len(per_leaf)}")
    return float(np.mean(per_leaf))


def grouped_cv(rows, features, outcome, seed):
    def matrix(rs):
        return np.asarray([[float(r[n]) for n in features] for r in rs], dtype=float)

    def fit_predict(train, test):
        xtr = matrix(train)
        xte = matrix(test)
        mu = xtr.mean(axis=0)
        sd = xtr.std(axis=0)
        sd[sd < 1e-12] = 1.0
        xtr = (xtr - mu) / sd
        xte = (xte - mu) / sd
        ytr = np.asarray([float(r[outcome]) for r in train])
        beta = np.linalg.lstsq(
            np.column_stack([np.ones(len(xtr)), xtr]),
            ytr,
            rcond=None,
        )[0]
        return np.column_stack([np.ones(len(xte)), xte]) @ beta

    worlds = sorted({int(r["world_index"]) for r in rows})
    if len(worlds) != 96 or len(rows) != 96 * REPS:
        raise ValueError(f"unexpected condition sample: {len(worlds)} worlds, {len(rows)} runs")
    rng = np.random.default_rng(seed)
    permuted = np.asarray(worlds)[rng.permutation(len(worlds))]
    folds = np.array_split(permuted, 5)
    predictions = {}
    truth = {}
    for fold in folds:
        heldout = {int(w) for w in fold}
        train = [r for r in rows if int(r["world_index"]) not in heldout]
        test = [r for r in rows if int(r["world_index"]) in heldout]
        p = fit_predict(train, test)
        for r, pred in zip(test, p):
            key = (int(r["world_index"]), int(r["replicate"]))
            predictions[key] = float(pred)
            truth[key] = float(r[outcome])

    keys = sorted(truth)
    y = np.asarray([truth[k] for k in keys])
    pred = np.asarray([predictions[k] for k in keys])
    rmse = float(np.sqrt(np.mean((y - pred) ** 2)))
    mae = float(np.mean(np.abs(y - pred)))
    ss = float(np.sum((y - y.mean()) ** 2))
    r2 = float(1.0 - np.sum((y - pred) ** 2) / ss) if ss > 0 else float("nan")

    # Conditional test-world bootstrap: CV models are held fixed; refitting
    # uncertainty is not included and is explicitly reported as a limitation.
    index_by_world = {
        w: np.asarray([i for i, key in enumerate(keys) if key[0] == w], dtype=int)
        for w in worlds
    }
    boot_rng = np.random.default_rng(seed + 100_000)
    rmse_draws = []
    for _ in range(BOOT):
        chosen = boot_rng.choice(np.asarray(worlds), size=len(worlds), replace=True)
        idx = np.concatenate([index_by_world[int(w)] for w in chosen])
        rmse_draws.append(float(np.sqrt(np.mean((y[idx] - pred[idx]) ** 2))))
    lo, hi = np.quantile(rmse_draws, [0.025, 0.975])
    return {
        "heldout_rmse": rmse,
        "heldout_mae": mae,
        "heldout_r2": r2,
        "conditional_world_bootstrap_rmse_95_interval": [float(lo), float(hi)],
        "folds": 5,
        "worlds": len(worlds),
        "runs": len(rows),
        "all_predictions_out_of_world": True,
        "_prediction_records": [
            {
                "world_index": int(key[0]),
                "replicate": int(key[1]),
                "outcome": float(truth[key]),
                "prediction": float(predictions[key]),
            }
            for key in keys
        ],
    }


def paired_world_bootstrap(pred_base, pred_extended, seed):
    base = {
        (r["world_index"], r["replicate"]): r
        for r in pred_base["_prediction_records"]
    }
    extended = {
        (r["world_index"], r["replicate"]): r
        for r in pred_extended["_prediction_records"]
    }
    if set(base) != set(extended):
        raise ValueError("baseline/extended prediction keys differ")
    worlds = sorted({k[0] for k in base})
    idx = {
        w: [(w, rep) for rep in range(REPS)]
        for w in worlds
    }
    rng = np.random.default_rng(seed)
    deltas = []
    for _ in range(BOOT):
        chosen = rng.choice(np.asarray(worlds), size=len(worlds), replace=True)
        keys = [key for w in chosen for key in idx[int(w)]]
        y = np.asarray([base[k]["outcome"] for k in keys])
        pb = np.asarray([base[k]["prediction"] for k in keys])
        pe = np.asarray([extended[k]["prediction"] for k in keys])
        deltas.append(float(np.sqrt(np.mean((y-pb)**2)) - np.sqrt(np.mean((y-pe)**2))))
    lo, hi = np.quantile(deltas, [0.025, 0.975])
    return {
        "mean_bootstrap_rmse_improvement": float(np.mean(deltas)),
        "interval_95": [float(lo), float(hi)],
        "bootstrap_draws": BOOT,
        "bootstrap_unit": "world cluster",
        "conditional_on_fitted_cv_models": True,
    }, deltas


def run(episodes: int):
    if episodes < 2:
        raise ValueError("episodes must be >= 2")
    v647 = load_v647()
    manifest, candidates, policies = v647.verify_and_load()
    cp_manifest_hash = hashlib.sha256(
        (PKG / "results/dev/uct_v6_44_checkpoints/manifest.json").read_bytes()
    ).hexdigest()
    search_seed_ledger_path = PKG / "results/dev/uct_v6_44_seed_ledger.json"
    search_seed_ledger_hash = hashlib.sha256(search_seed_ledger_path.read_bytes()).hexdigest()
    search_seed_ledger = json.loads(search_seed_ledger_path.read_text())
    search_seeds = {int(e["search_seed"]) for e in search_seed_ledger["entries"]}
    evaluation_seeds = {
        evaluation_seed(d, model, world, leaf_index)
        for d in (3, 4)
        for model in MODELS
        for world in range(96)
        for leaf_index in range(4)
    }
    seed_overlap = search_seeds.intersection(evaluation_seeds)
    if seed_overlap:
        raise ValueError(f"evaluation/search RNG seed overlap: {sorted(seed_overlap)[:5]}")

    candidate_groups = defaultdict(list)
    policy_groups = defaultdict(dict)
    for row in candidates:
        key = (
            int(row["depth"]), row["reward_model"], int(row["world_index"]),
            float(row["exploration"]), int(row["replicate"]),
        )
        candidate_groups[key].append(row)
    for row in policies:
        key = (
            int(row["depth"]), row["reward_model"], int(row["world_index"]),
            float(row["exploration"]), int(row["replicate"]),
        )
        leaf = tuple(row["leaf_key"])
        if leaf in policy_groups[key]:
            raise ValueError(f"duplicate policy map {key} {leaf}")
        policy_groups[key][leaf] = row

    result_rows = []
    world_envs = {}
    eval_cache = {}
    for key in sorted(candidate_groups):
        depth, model, world, coefficient, replicate = key
        rows = candidate_groups[key]
        if len(rows) != 4:
            raise ValueError(f"{key}: expected four candidate records")
        leaf_keys = sorted(tuple(r["leaf_key"]) for r in rows)
        by_leaf = policy_groups[key]
        if set(by_leaf) != set(leaf_keys):
            raise ValueError(f"{key}: candidate/policy leaf mismatch")

        world_key = (depth, model, world)
        if world_key not in world_envs:
            world_envs[world_key] = sample_bandit_tree(
                v647.cfg(depth, model), v647.world_seed(depth, model, world)
            )
        env = world_envs[world_key]

        leaf_scores = []
        leaf_ses = []
        nodes = []
        wall = []
        coverage = []
        for leaf_index, leaf in enumerate(leaf_keys):
            policy_row = by_leaf[leaf]
            policy = policy_row["policy"]
            prefix, first_action = leaf
            # Every policy for this world/leaf/coefficient shares the same
            # independent evaluation draws (common random numbers).
            cache_key = (depth, model, world, leaf_index)
            if cache_key not in eval_cache:
                rng = np.random.default_rng(
                    evaluation_seed(depth, model, world, leaf_index)
                )
                remaining = depth - len(prefix)
                eval_cache[cache_key] = (
                    rng.random((episodes, remaining)),
                    rng.standard_normal(episodes),
                )
            uniforms, normals = eval_cache[cache_key]
            score = evaluate_fixed_first_action(
                env, prefix, first_action, policy, uniforms, normals
            )
            leaf_scores.append(score["mean_reward"])
            leaf_ses.append(score["standard_error"])
            cr = next(r for r in rows if tuple(r["leaf_key"]) == leaf)
            nodes.append(float(cr["tree_nodes_total"]))
            wall.append(float(cr["search_wall_seconds"]))
            coverage.append(float(cr["visited_state_fraction"]))

        result_rows.append({
            "depth": depth,
            "reward_model": model,
            "world_index": world,
            "exploration": coefficient,
            "replicate": replicate,
            "mean_realized_return": float(np.mean(leaf_scores)),
            "mean_evaluation_mc_se": float(np.sqrt(np.sum(np.square(leaf_ses))) / 4.0),
            "tree_nodes_total": float(np.mean(nodes)),
            "search_wall_seconds": float(np.mean(wall)),
            "mean_visited_state_fraction": float(np.mean(coverage)),
            "mean_peer_disagreement": build_peer_disagreement(
                {
                    leaf: {
                        peer_rep: policy_groups[
                            (depth, model, world, coefficient, peer_rep)
                        ][leaf]
                        for peer_rep in range(REPS)
                    }
                    for leaf in leaf_keys
                },
                replicate,
            ),
        })

    condition_groups = defaultdict(list)
    for row in result_rows:
        condition_groups[(row["depth"], row["reward_model"], row["exploration"])].append(row)

    conditions = []
    for i, (condition, rows) in enumerate(sorted(condition_groups.items())):
        depth, model, coefficient = condition
        baseline = ["tree_nodes_total", "search_wall_seconds", "mean_visited_state_fraction"]
        extended = baseline + ["mean_peer_disagreement"]
        b = grouped_cv(rows, baseline, "mean_realized_return", RNG_SEED + i)
        x = grouped_cv(rows, extended, "mean_realized_return", RNG_SEED + i)
        paired, _ = paired_world_bootstrap(b, x, RNG_SEED + 200_000 + i)
        b_public = {k: v for k, v in b.items() if not k.startswith("_")}
        x_public = {k: v for k, v in x.items() if not k.startswith("_")}
        eval_ses = np.asarray([r["mean_evaluation_mc_se"] for r in rows], dtype=float)
        outcome_sd = float(np.std([r["mean_realized_return"] for r in rows], ddof=1))
        conditions.append({
            "depth": depth,
            "reward_model": model,
            "exploration": coefficient,
            "evaluation_mc_se_mean": float(np.mean(eval_ses)),
            "evaluation_mc_se_p95": float(np.quantile(eval_ses, 0.95)),
            "run_outcome_sd": outcome_sd,
            "mean_eval_se_to_run_sd_ratio": (
                float(np.mean(eval_ses) / outcome_sd) if outcome_sd > 0 else None
            ),
            "baseline_features": baseline,
            "extended_features": extended,
            "baseline_model": b_public,
            "extended_model": x_public,
            "rmse_improvement_baseline_minus_extended":
                b["heldout_rmse"] - x["heldout_rmse"],
            "relative_rmse_reduction": (
                (b["heldout_rmse"] - x["heldout_rmse"]) / b["heldout_rmse"]
                if b["heldout_rmse"] > 0 else None
            ),
            "paired_rmse_improvement_conditional_world_bootstrap": paired,
            "_base_predictions": b["_prediction_records"],
            "_extended_predictions": x["_prediction_records"],
        })

    # One descriptive macro-average across all 12 fixed cells. Resample each
    # depth×reward world once and preserve pairing across all three coefficients.
    macro_rng = np.random.default_rng(RNG_SEED + 900_000)
    strata = sorted({(c["depth"], c["reward_model"]) for c in conditions})
    by_condition = {}
    for c in conditions:
        key = (c["depth"], c["reward_model"], c["exploration"])
        by_condition[key] = {
            (r["world_index"], r["replicate"]): r
            for r in c["_base_predictions"]
        }, {
            (r["world_index"], r["replicate"]): r
            for r in c["_extended_predictions"]
        }
    macro_draws = []
    for _ in range(BOOT):
        stratum_worlds = {
            s: np.arange(96, dtype=int)[macro_rng.integers(0, 96, size=96)]
            for s in strata
        }
        cell_reductions = []
        for c in conditions:
            key = (c["depth"], c["reward_model"], c["exploration"])
            base_map, ext_map = by_condition[key]
            sampled_worlds = stratum_worlds[(c["depth"], c["reward_model"])]
            keys = [(int(w), rep) for w in sampled_worlds for rep in range(REPS)]
            y = np.asarray([base_map[k]["outcome"] for k in keys])
            pb = np.asarray([base_map[k]["prediction"] for k in keys])
            pe = np.asarray([ext_map[k]["prediction"] for k in keys])
            rmse_b = float(np.sqrt(np.mean((y-pb)**2)))
            rmse_e = float(np.sqrt(np.mean((y-pe)**2)))
            cell_reductions.append((rmse_b-rmse_e)/rmse_b if rmse_b > 0 else 0.0)
        macro_draws.append(float(np.mean(cell_reductions)))
    macro_lo, macro_hi = np.quantile(macro_draws, [0.025, 0.975])
    macro_point = float(np.mean([c["relative_rmse_reduction"] for c in conditions]))
    for c in conditions:
        c.pop("_base_predictions", None)
        c.pop("_extended_predictions", None)

    out = {
        "experiment": "uct_realized_return_external_outcome_diagnostic_v6_49",
        "classification": (
            "development-only outcome-construct audit; reuses v6.44 latent worlds "
            "and frozen UCT policies; uses fresh independent evaluation RNG; "
            "not an independent world replication or confirmatory experiment"
        ),
        "source_checkpoint_manifest_sha256": cp_manifest_hash,
        "design": {
            "worlds_per_depth_reward_stratum": 96,
            "runs_per_world_coefficient": REPS,
            "candidate_leaves_per_run": 4,
            "conditions": 12,
            "evaluation_episodes_per_candidate_policy": episodes,
            "outcome": (
                "mean realized terminal reward from independent evaluation rollouts "
                "under each frozen candidate first action and extracted continuation policy"
            ),
            "baseline_predictors": [
                "tree_nodes_total", "search_wall_seconds", "mean_visited_state_fraction"
            ],
            "incremental_predictor": "mean_peer_disagreement",
            "cross_validation": (
                "deterministic five-fold grouped-by-world; all eight run records "
                "from a world remain in one fold"
            ),
            "evaluation_randomness": (
                "domain-separated deterministic evaluation streams; common random "
                "numbers shared across UCT policies for the same world/candidate leaf"
            ),
            "search_grid_frozen": list(GRID),
            "no_new_uct_searches": True,
            "no_new_search_seed_manifest": True,
        },
        "validation": {
            "checkpoint_units": len(manifest["completed_units"]),
            "checkpoint_hashes_verified": True,
            "candidate_records": len(candidates),
            "policy_maps": len(policies),
            "run_level_records": len(result_rows),
            "distinct_evaluation_rng_streams": len(eval_cache),
            "total_policy_evaluation_episodes": len(policies) * episodes,
            "search_seed_ledger_sha256": search_seed_ledger_hash,
            "evaluation_seed_count": len(evaluation_seeds),
            "evaluation_search_seed_overlap": len(seed_overlap),
            "all_cv_predictions_out_of_world": all(
                c["baseline_model"]["all_predictions_out_of_world"]
                and c["extended_model"]["all_predictions_out_of_world"]
                for c in conditions
            ),
        },
        "macro_average_relative_rmse_reduction": {
            "equal_weighted_across_12_fixed_conditions": macro_point,
            "paired_stratified_world_bootstrap_95_interval": [
                float(macro_lo), float(macro_hi)
            ],
            "bootstrap_draws": BOOT,
            "bootstrap_unit": "world cluster within depth×reward stratum; paired across exploration coefficients",
            "conditional_on_fitted_cv_models": True,
            "status": "exploratory descriptive aggregate; not a confirmatory acceptance test",
        },
        "condition_results": conditions,
        "limitations": [
            "This reuses v6.44 latent worlds and policies; fresh evaluation RNG does not make it an independent world replication.",
            "The benchmark simulator uses latent arm means to generate realized reward samples, but no oracle-optimal action, oracle mismatch, exact regret, or Bellman gap is used as the predictive outcome.",
            "Peer disagreement still requires eight search replicas per world/coefficient; its runtime and operational availability are not included in the predictor's current cost accounting.",
            "The outcome is an independent Monte Carlo estimate of realized reward, not a live deployment study.",
            "The bootstrap intervals are conditional on the fitted grouped-CV models; they do not include model-refitting/training-sample uncertainty.",
            "The 12 condition-level intervals are exploratory and not multiplicity-adjusted.",
            "Predictive association does not establish causality or that disagreement-guided intervention improves decisions.",
            "No exploration coefficient is selected; the frozen grid is retained.",
        ],
    }
    out_path = PKG / "results/dev/uct_realized_return_external_outcome_v6_49.json"
    out_path.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({
        "output": str(out_path),
        "conditions": len(conditions),
        "run_level_records": len(result_rows),
        "episodes_per_candidate": episodes,
        "macro_average_relative_rmse_reduction": macro_point,
        "macro_bootstrap_95_interval": [float(macro_lo), float(macro_hi)],
        "rmse_improvement": [
            {
                "depth": c["depth"],
                "reward_model": c["reward_model"],
                "exploration": c["exploration"],
                "baseline": c["baseline_model"]["heldout_rmse"],
                "extended": c["extended_model"]["heldout_rmse"],
                "delta": c["rmse_improvement_baseline_minus_extended"],
            }
            for c in conditions
        ],
    }, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--episodes", type=int, default=EPISODES_DEFAULT)
    args = parser.parse_args()
    run(args.episodes)


if __name__ == "__main__":
    main()
