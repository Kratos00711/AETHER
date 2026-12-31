"""Budget-separated BMPS multi-option reproduction harness.

Implements the paper's three data stages: 10 BO policy proposals evaluated on
1,000 training episodes each; the five best candidates evaluated on 5,000
selection episodes each; and the selected candidate evaluated on 2,000 held-out
test episodes. Smaller budgets are allowed for smoke tests and pilots, but such
runs must not be described as a paper-scale reproduction.
"""
from __future__ import annotations

import math
import hashlib
import json
import numpy as np
from scipy.stats import norm
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import Matern, WhiteKernel, ConstantKernel

from .bmps import run_bmps_multi_episode


def _episode_seeds(rng: np.random.Generator, n: int) -> list[int]:
    return [int(x) for x in rng.integers(0, 2**32, size=n, dtype=np.uint32)]


def _weights_from_unit(x: np.ndarray, horizon: int) -> tuple[float, float, float, float]:
    w1 = float(np.clip(x[0], 0.0, 1.0))
    w2 = float((1.0 - w1) * np.clip(x[1], 0.0, 1.0))
    w3 = float(1.0 - w1 - w2)
    w4 = float(1.0 + np.clip(x[2], 0.0, 1.0) * (horizon - 1))
    return w1, w2, w3, w4


def _seed_manifest_sha256(seeds):
    payload = json.dumps([int(x) for x in seeds], separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _evaluate(weights, seeds, *, arms, horizon, cost, mc_samples, episode_runner=None):
    runner = episode_runner or run_bmps_multi_episode
    returns = np.asarray([
        runner(seed, weights, arms=arms, horizon=horizon,
               cost=cost, mc_samples=mc_samples)[0]
        for seed in seeds
    ], dtype=float)
    if returns.size == 0 or not np.all(np.isfinite(returns)):
        raise RuntimeError("BMPS evaluation produced empty or non-finite returns")
    return {
        "mean": float(returns.mean()),
        "sd": float(returns.std(ddof=1)) if returns.size > 1 else 0.0,
        "se": float(returns.std(ddof=1) / math.sqrt(returns.size)) if returns.size > 1 else 0.0,
        "n": int(returns.size),
    }


def run_bmps_multi_paper_protocol(
    *, arms: int, cost: float, seed: int | None, horizon: int = 25,
    bo_iterations: int = 10, train_episodes: int = 1000,
    selection_top_k: int = 5, selection_episodes: int = 5000,
    test_episodes: int = 2000, mc_samples: int = 3000,
    initial_random: int = 3,
    selection_budget_mode: str = "per_candidate",
    ei_xi: float = 1e-3,
    ei_candidate_pool: int = 512,
    episode_runner=None, phase_runner=None,
    manifest_rng_bindings=None, manifest_root_ids: dict[str, str] | None = None,
    legacy_rng_mode: str | None = None,
):
    """Run BMPS with strictly separated train, selection, and test episodes.

    Training/test budgets match the reported counts. The default shortlist mode
    is the explicitly declared per-candidate interpretation; source wording is
    ambiguous versus a pooled-total interpretation. This is not confirmatory.
    """
    ints = {
        "arms": arms, "horizon": horizon, "bo_iterations": bo_iterations,
        "train_episodes": train_episodes, "selection_top_k": selection_top_k,
        "selection_episodes": selection_episodes, "test_episodes": test_episodes,
        "mc_samples": mc_samples, "initial_random": initial_random,
        "ei_candidate_pool": ei_candidate_pool,
    }
    for name, value in ints.items():
        if isinstance(value, (bool, np.bool_)) or not isinstance(value, (int, np.integer)) or int(value) < 1:
            raise ValueError(f"{name} must be a positive integer")
    if arms < 2 or horizon < 2:
        raise ValueError("arms >= 2 and horizon >= 2 are required")
    if selection_budget_mode not in {"per_candidate", "pooled_total"}:
        raise ValueError("selection_budget_mode must be per_candidate or pooled_total")
    if not np.isfinite(ei_xi) or ei_xi < 0:
        raise ValueError("ei_xi must be finite and non-negative")
    if selection_top_k > bo_iterations:
        raise ValueError("selection_top_k cannot exceed bo_iterations")
    if initial_random > bo_iterations:
        raise ValueError("initial_random cannot exceed bo_iterations")
    if selection_budget_mode == "pooled_total":
        if selection_episodes < selection_top_k or selection_episodes % selection_top_k:
            raise ValueError("pooled_total selection_episodes must be >= top_k and divisible by top_k")
        selection_episodes_per_candidate = selection_episodes // selection_top_k
    else:
        selection_episodes_per_candidate = selection_episodes
    if not np.isfinite(cost) or cost < 0:
        raise ValueError("cost must be finite and non-negative")
    manifest_mode = manifest_rng_bindings is not None
    if legacy_rng_mode not in {None, "historical_compatibility"}:
        raise ValueError("legacy_rng_mode must be None or historical_compatibility")
    if manifest_mode:
        if episode_runner is not None and not getattr(
                episode_runner, "manifest_rng_lineage_complete", False):
            raise ValueError(
                "custom episode_runner in manifest mode must attest complete RNG lineage; "
                "use the built-in registered runner or an audited adapter"
            )
        expected_roots = {"optimizer", "training", "selection", "test"}
        if seed is not None:
            raise ValueError("seed must be None when manifest_rng_bindings are supplied")
        if legacy_rng_mode is not None:
            raise ValueError("legacy_rng_mode cannot be combined with manifest RNG bindings")
        if not isinstance(manifest_root_ids, dict) or set(manifest_root_ids) != expected_roots:
            raise ValueError("manifest_root_ids must map optimizer, training, selection, and test")
        if any(not isinstance(v, str) or not v.strip() for v in manifest_root_ids.values()):
            raise ValueError("manifest root IDs must be non-empty strings")
        if not callable(getattr(manifest_rng_bindings, "generator", None)):
            raise TypeError("manifest_rng_bindings must provide generator(root_id, role, purpose)")
        if getattr(manifest_rng_bindings, "handoff_scope", None) != "shared_sqlite_manifest_registry":
            raise TypeError("manifest RNG bindings must durably register uint32 handoffs in the shared manifest registry")
        for method in ("uint32_seed", "uint32_seeds"):
            if not callable(getattr(manifest_rng_bindings, method, None)):
                raise TypeError(f"manifest_rng_bindings must provide {method}(...) handoff support")
    elif manifest_root_ids is not None:
        raise ValueError("manifest_root_ids require manifest_rng_bindings")
    else:
        if legacy_rng_mode != "historical_compatibility":
            raise ValueError("legacy RNG requires explicit legacy_rng_mode='historical_compatibility'")
        if isinstance(seed, (bool, np.bool_)) or not isinstance(seed, (int, np.integer)) or int(seed) < 0:
            raise ValueError("seed must be a non-negative integer")

    if episode_runner is not None and not callable(episode_runner):
        raise ValueError("episode_runner must be callable or None")
    if phase_runner is not None and not callable(phase_runner):
        raise ValueError("phase_runner must be callable or None")
    def execute_phase(name, fn):
        return phase_runner(name, fn) if phase_runner is not None else fn()

    if manifest_mode:
        proposal_rng, proposal_record = manifest_rng_bindings.generator(
            root_id=manifest_root_ids["optimizer"], role="optimizer", purpose="bmps-bo-proposals")
        gp_random_handoffs = [manifest_rng_bindings.uint32_seed(
            root_id=manifest_root_ids["optimizer"], role="optimizer",
            purpose=f"bmps-gp-optimizer-random-state-{i}")
            for i in range(max(0, bo_iterations - initial_random))]
        gp_random_states = [seed_value for seed_value, _ in gp_random_handoffs]
        train_seed_values, train_record = manifest_rng_bindings.uint32_seeds(
            root_id=manifest_root_ids["training"], role="evaluation",
            purpose="bmps-training-episode-seeds", count=bo_iterations * train_episodes)
        select_seed_values, select_record = manifest_rng_bindings.uint32_seeds(
            root_id=manifest_root_ids["selection"], role="evaluation",
            purpose="bmps-selection-episode-seeds", count=selection_episodes_per_candidate)
        test_seed_values, test_record = manifest_rng_bindings.uint32_seeds(
            root_id=manifest_root_ids["test"], role="evaluation",
            purpose="bmps-test-episode-seeds", count=test_episodes)
        train_seeds = [train_seed_values[i * train_episodes:(i + 1) * train_episodes]
                       for i in range(bo_iterations)]
        selection_seeds = select_seed_values
        test_seeds = test_seed_values
        rng_lineage = {"mode": "manifest_bound", "roots": dict(manifest_root_ids),
                       "streams": [proposal_record, train_record, select_record, test_record],
                       "gp_random_state_handoffs": [record for _, record in gp_random_handoffs],
                       "gp_random_states": gp_random_states,
                       "bindings_audit": manifest_rng_bindings.audit_record()}
    else:
        root = np.random.SeedSequence(int(seed))
        proposal_ss, train_ss, select_ss, test_ss = root.spawn(4)
        proposal_rng = np.random.default_rng(proposal_ss)
        train_rng = np.random.default_rng(train_ss)
        select_rng = np.random.default_rng(select_ss)
        test_rng = np.random.default_rng(test_ss)
        gp_random_states = [int(seed) + i for i in range(bo_iterations)]
        rng_lineage = {"mode": "legacy_root_seed", "seed": int(seed),
                       "legacy_gp_random_state_rule": "root_seed_plus_bo_iteration_index"}

        train_seeds = [_episode_seeds(train_rng, train_episodes) for _ in range(bo_iterations)]
        selection_seeds = _episode_seeds(select_rng, selection_episodes_per_candidate)
        test_seeds = _episode_seeds(test_rng, test_episodes)
    train_seed_list = [s for batch in train_seeds for s in batch]
    train_seed_set = set(train_seed_list)
    selection_seed_set = set(selection_seeds)
    test_seed_set = set(test_seeds)
    if len(train_seed_set) != len(train_seed_list):
        raise RuntimeError("duplicate episode seed within training partition")
    if len(selection_seed_set) != len(selection_seeds):
        raise RuntimeError("duplicate episode seed within selection partition")
    if len(test_seed_set) != len(test_seeds):
        raise RuntimeError("duplicate episode seed within test partition")
    if (train_seed_set & selection_seed_set or train_seed_set & test_seed_set
            or selection_seed_set & test_seed_set):
        raise RuntimeError("episode seed collision across data partitions")
    if manifest_mode:
        all_episode_seeds = train_seed_set | selection_seed_set | test_seed_set
        if len(set(gp_random_states)) != len(gp_random_states):
            raise RuntimeError("duplicate GP optimizer random state in manifest-bound stream")
        if set(gp_random_states) & all_episode_seeds:
            raise RuntimeError("GP optimizer seed collides with a manifest-bound episode seed")

        def tracked_runner(root_name, partition, episode_indices):
            root_id=manifest_root_ids[root_name]
            seed_to_index={int(value):int(index) for index,value in enumerate(episode_indices)}
            def run(seed, weights, **kwargs):
                seed=int(seed)
                if seed not in seed_to_index:
                    raise RuntimeError("episode seed is absent from its manifest partition")
                episode_index=seed_to_index[seed]
                def register_child(child_seed, decision_index):
                    manifest_rng_bindings.register_derived_uint32_seed(
                        seed_uint32=int(child_seed),root_id=root_id,role="policy",
                        purpose=(f"bmps-{partition}-episode-{episode_index}-"
                                 f"feature-decision-{int(decision_index)}"))
                return run_bmps_multi_episode(
                    seed,weights,derived_uint32_handoff=register_child,**kwargs)
            return run
        if episode_runner is None:
            train_runner=tracked_runner("training","training",train_seed_list)
            selection_runner=tracked_runner("selection","selection",selection_seeds)
            test_runner=tracked_runner("test","test",test_seeds)
        else:
            # Explicitly audited custom adapters own their declared lineage.
            train_runner=selection_runner=test_runner=episode_runner
    else:
        train_runner=selection_runner=test_runner=episode_runner

    X: list[np.ndarray] = []
    train_records = []
    for iteration in range(bo_iterations):
        def propose():
            if iteration < initial_random:
                return proposal_rng.uniform(0.0, 1.0, size=3)
            gp = GaussianProcessRegressor(
                kernel=ConstantKernel(1.0) * Matern(nu=2.5) + WhiteKernel(1e-5),
                normalize_y=True, random_state=(gp_random_states[iteration - initial_random]
                    if manifest_mode else gp_random_states[iteration]),
                n_restarts_optimizer=1,
            )
            gp.fit(np.asarray(X), np.asarray([r["train"]["mean"] for r in train_records]))
            candidates = proposal_rng.uniform(0.0, 1.0, size=(ei_candidate_pool, 3))
            mu, sd = gp.predict(candidates, return_std=True)
            best = max(r["train"]["mean"] for r in train_records)
            z = (mu - best - ei_xi) / np.maximum(sd, 1e-12)
            ei = (mu - best - ei_xi) * norm.cdf(z) + sd * norm.pdf(z)
            return candidates[int(np.argmax(ei))]
        x = execute_phase("tuning", propose)
        weights = _weights_from_unit(x, horizon)
        train_result = execute_phase("training", lambda: _evaluate(
            weights, train_seeds[iteration], arms=arms, horizon=horizon,
            cost=cost, mc_samples=mc_samples, episode_runner=train_runner))
        X.append(np.asarray(x, dtype=float))
        train_records.append({"iteration": iteration + 1, "weights": list(weights), "train": train_result})

    ranked = execute_phase("tuning", lambda: sorted(range(bo_iterations), key=lambda i: train_records[i]["train"]["mean"], reverse=True))
    shortlist = ranked[:selection_top_k]
    selection_records = []
    for i in shortlist:
        rec = train_records[i]
        score = execute_phase("validation", lambda: _evaluate(
            tuple(rec["weights"]), selection_seeds, arms=arms, horizon=horizon,
            cost=cost, mc_samples=mc_samples, episode_runner=selection_runner))
        selection_records.append({"iteration": rec["iteration"], "weights": rec["weights"],
                                  "selection": score})
    winner = execute_phase("tuning", lambda: max(selection_records, key=lambda r: r["selection"]["mean"]))
    test_result = execute_phase("test", lambda: _evaluate(
        tuple(winner["weights"]), test_seeds, arms=arms, horizon=horizon,
        cost=cost, mc_samples=mc_samples, episode_runner=test_runner))

    if manifest_mode:
        # Include child feature-seed registrations created during episode calls.
        rng_lineage["bindings_audit"] = manifest_rng_bindings.audit_record()

    return {
        "protocol": "BMPS_multi_option_budget_separated_v2",
        "classification": "development_replication_not_confirmatory",
        "rng_lineage": rng_lineage,
        "condition": {"arms": int(arms), "horizon_total_actions": int(horizon),
                      "max_computations": int(horizon - 1), "cost": float(cost),
                      "mc_samples_per_feature_call": int(mc_samples)},
        "bo_implementation_variant": {
            "classification": "declared_reproducible_implementation_choice_not_author_setting",
            "gp_kernel": "ConstantKernel(1.0) * Matern(nu=2.5) + WhiteKernel(1e-5)",
            "gp_normalize_y": True,
            "gp_optimizer_restarts": 1,
            "gp_random_state": ("manifest_bound_optimizer_stream_uint32" if manifest_mode
                                 else "root_seed_plus_bo_iteration_index"),
            "acquisition": "expected_improvement",
            "ei_xi": float(ei_xi),
            "ei_candidate_pool_size": int(ei_candidate_pool),
            "initial_design": {"strategy": "uniform_unit_cube", "random_points": int(initial_random)},
            "weight_map": "stick_breaking_from_three_uniform_unit_cube_coordinates",
            "proposal_rng": "numpy_default_rng_from_seedsequence_child_stream",
            "candidate_pool_sampling": "uniform_unit_cube_each_bo_iteration",
        },
        "budgets": {"bo_iterations": int(bo_iterations), "train_episodes_per_iteration": int(train_episodes),
                    "selection_top_k": int(selection_top_k),
                    "selection_budget_mode": selection_budget_mode,
                    "selection_budget_interpretation": ("declared_per_candidate_variant" if selection_budget_mode == "per_candidate" else "declared_pooled_total_equal_allocation_variant"),
                    "selection_budget_input": int(selection_episodes),
                    "selection_episodes_per_candidate": int(selection_episodes_per_candidate),
                    "selection_candidate_episode_evaluations_total": int(selection_top_k * selection_episodes_per_candidate),
                    "test_episodes": int(test_episodes)},
        "train": train_records,
        "selection": selection_records,
        "selected_weights": winner["weights"],
        "test": test_result,
        "partition_audit": {"train_unique_seeds": len(train_seed_set),
                            "selection_unique_seeds": len(selection_seed_set),
                            "test_unique_seeds": len(test_seed_set),
                            "train_seed_manifest_sha256": _seed_manifest_sha256(train_seed_list),
                            "selection_seed_manifest_sha256": _seed_manifest_sha256(selection_seeds),
                            "test_seed_manifest_sha256": _seed_manifest_sha256(test_seeds),
                            "candidate_selection_uses_common_random_numbers": True,
                            "pairwise_disjoint": True},
    }
