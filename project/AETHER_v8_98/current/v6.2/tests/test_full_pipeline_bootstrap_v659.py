import gzip
import json

import numpy as np
import pytest
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from aether_v6.full_pipeline_bootstrap_v659 import (
    paired_cluster_bootstrap_nested_cv,
    write_development_report_json,
)
from aether_v6.raw_episode_capture_v656 import SCHEMA_VERSION, write_episode_records_jsonl_gz
from aether_v6.v649_analysis_schema_v655 import adapt_v649_run_records, validate_v649_run_records


def make_capture_and_run_rows(n_worlds=18, episodes=4):
    episode_rows = []
    run_rows = []
    for w in range(n_worlds):
        world = f"world-{w:02d}"
        latent = (w - (n_worlds - 1) / 2) / n_worlds
        rewards = []
        for ep in range(episodes):
            reward = 2.0 + 1.7 * latent + 0.08 * (ep - 1.5) + 0.03 * ((w + ep) % 3)
            rewards.append(reward)
            pair = f"3|correlated_gaussian|{world}|leaf-0"
            episode_rows.append({
                "schema_version": SCHEMA_VERSION,
                "experiment_id": "v659-e2e-development-fixture",
                "dataset_role": "development",
                "source_checkpoint_manifest_sha256": "a" * 64,
                "environment_config_sha256": "b" * 64,
                "depth": 3,
                "reward_model": "correlated_gaussian",
                "source_world_id": world,
                "exploration": 0.5,
                "replicate": 0,
                "leaf_id": "leaf-0",
                "policy_id": f"{pair}|0.5|0",
                "policy_sha256": "c" * 64,
                "evaluation_stream_id": pair,
                "pairing_block_id": pair,
                "evaluation_seed": 659000 + w,
                "rng_bit_generator": "PCG64",
                "rng_library_version": "numpy-test",
                "exogenous_draws_sha256": (f"{w + 1:064x}"),
                "episode_index": ep,
                "terminal_arm_index": (w + ep) % 8,
                "terminal_reward": reward,
            })
        run_rows.append({
            "depth": 3,
            "reward_model": "correlated_gaussian",
            "world_index": world,
            "exploration": 0.5,
            "replicate": 0,
            "mean_realized_return": float(np.mean(rewards)),
            "mean_evaluation_mc_se": float(np.std(rewards, ddof=1) / np.sqrt(episodes)),
            "tree_nodes_total": 20.0 + 2.0 * w,
            "search_wall_seconds": 0.01 + 0.001 * w,
            "mean_visited_state_fraction": 0.2 + 0.6 * w / n_worlds,
            "mean_peer_disagreement": 0.1 + 0.7 * ((w * 7) % n_worlds) / n_worlds,
        })
    return episode_rows, run_rows


def models():
    a = Pipeline([("scale", StandardScaler()), ("reg", Ridge())])
    b = DummyRegressor(strategy="mean")
    return a, b


def test_end_to_end_capture_validation_nested_cv_bootstrap_and_report(tmp_path):
    episode_rows, raw_run_rows = make_capture_and_run_rows()
    artifact = tmp_path / "episodes.jsonl.gz"
    manifest = write_episode_records_jsonl_gz(
        iter(episode_rows), artifact,
        expected_records=len(episode_rows),
        expected_episodes_per_policy=4,
        expected_policies_per_pairing_block=1,
    )
    persisted = [json.loads(line) for line in gzip.open(artifact, "rt", encoding="utf-8")]
    assert len(persisted) == len(episode_rows)
    assert manifest["record_count"] == len(episode_rows)

    records = adapt_v649_run_records(raw_run_rows)
    audit = validate_v649_run_records(records, expected_worlds=18, expected_replicates=1)
    assert audit["n_rows"] == 18

    a, b = models()
    result = paired_cluster_bootstrap_nested_cv(
        records, a, b,
        param_grid_a={"reg__alpha": [0.1, 1.0]},
        n_bootstrap=20,
        n_outer_splits=3,
        n_inner_splits=2,
        seed=6592026,
        legacy_rng_mode="historical_compatibility",
    )
    assert result["analysis_classification"].startswith("development-only")
    assert result["n_bootstrap_valid"] == 20
    assert len(result["bootstrap_deltas"]) == 20
    assert result["point_estimates"]["rmse_a"] >= 0
    assert len(result["bootstrap_summary"]["percentile_95_ci"]) == 2
    assert result["source_world_grouping"].startswith("original source_world_id")
    assert result["refitting"].startswith("inner candidate selection")
    assert result["schema_audit"]["n_rows"] == 18


def test_bootstrap_is_deterministic_for_fixed_development_fixture():
    _, raw = make_capture_and_run_rows()
    records = adapt_v649_run_records(raw)
    a, b = models()
    kwargs = dict(param_grid_a={"reg__alpha": [0.1, 1.0]}, n_bootstrap=20,
                  n_outer_splits=3, n_inner_splits=2, seed=12345,
                  legacy_rng_mode="historical_compatibility")
    first = paired_cluster_bootstrap_nested_cv(records, a, b, **kwargs)
    second = paired_cluster_bootstrap_nested_cv(records, a, b, **kwargs)
    assert first["bootstrap_deltas"] == second["bootstrap_deltas"]
    assert first["point_estimates"] == second["point_estimates"]


def test_bootstrap_rejects_implicit_legacy_seed():
    _, raw = make_capture_and_run_rows()
    records = adapt_v649_run_records(raw)
    a, b = models()
    with pytest.raises(ValueError, match="explicit legacy_rng_mode"):
        paired_cluster_bootstrap_nested_cv(records, a, b, n_bootstrap=20,
            n_outer_splits=3, n_inner_splits=2, seed=7)


def test_bootstrap_rejects_multiple_condition_cells():
    _, raw = make_capture_and_run_rows()
    raw.append({**raw[0], "world_index": "another-world", "exploration": 0.7})
    records = adapt_v649_run_records(raw)
    a, b = models()
    with pytest.raises(ValueError, match="exactly one fixed condition"):
        paired_cluster_bootstrap_nested_cv(records, a, b, n_bootstrap=20,
                                           n_outer_splits=3, n_inner_splits=2)


def test_bootstrap_requires_at_least_twenty_resamples():
    _, raw = make_capture_and_run_rows()
    records = adapt_v649_run_records(raw)
    a, b = models()
    with pytest.raises(ValueError, match="n_bootstrap"):
        paired_cluster_bootstrap_nested_cv(records, a, b, n_bootstrap=10,
                                           n_outer_splits=3, n_inner_splits=2)


def test_development_report_is_hashed_and_never_overwritten(tmp_path):
    _, raw = make_capture_and_run_rows()
    records = adapt_v649_run_records(raw)
    a, b = models()
    result = paired_cluster_bootstrap_nested_cv(
        records, a, b, n_bootstrap=20, n_outer_splits=3,
        n_inner_splits=2, seed=77, legacy_rng_mode="historical_compatibility",
    )
    path = tmp_path / "development-report.json"
    manifest = write_development_report_json(result, path)
    assert path.exists()
    assert len(manifest["sha256"]) == 64
    saved = json.loads(path.read_text())
    assert saved["report_classification"].startswith("development-only")
    with pytest.raises(FileExistsError, match="overwrite"):
        write_development_report_json(result, path)


def test_bootstrap_manifest_bound_rng_is_seedless_and_records_role_lineage():
    class Bindings:
        def __init__(self):
            self.calls = []
            self.handoff_scope = "shared_sqlite_manifest_registry"

        def generator(self, *, root_id, role, purpose):
            self.calls.append((root_id, role, purpose))
            stream_seed = 7100 + len(self.calls)
            return np.random.default_rng(stream_seed), {
                "root_id": root_id, "role": role, "purpose": purpose,
                "stream_seed_fixture": stream_seed,
            }

        def audit_record(self):
            return {"issued_stream_count": len(self.calls)}

        def uint32_seeds(self, *, root_id, role, purpose, count):
            rng, rec = self.generator(root_id=root_id, role=role, purpose=purpose)
            rec = {**rec, "count": count, "registry": "synthetic-test-fixture"}
            return [int(x) for x in rng.integers(0, 2**32, size=count, dtype=np.uint32)], rec

    _, raw = make_capture_and_run_rows()
    records = adapt_v649_run_records(raw)
    bindings = Bindings()
    estimator_a, estimator_b = models()
    result = paired_cluster_bootstrap_nested_cv(
        records, estimator_a, estimator_b, n_bootstrap=20,
        n_outer_splits=3, n_inner_splits=2, seed=None,
        manifest_rng_bindings=bindings, bootstrap_root_id="bootstrap",
        evaluation_root_id="evaluation",
    )
    assert result["rng_lineage"]["mode"] == "manifest_bound"
    assert result["rng_lineage"]["bindings_audit"]["issued_stream_count"] == 2
    assert len(result["rng_lineage"]["bootstrap_fold_seeds"]) == 20
    assert len(set(result["rng_lineage"]["bootstrap_fold_seeds"])) == 20
    assert bindings.calls == [
        ("bootstrap", "bootstrap", "nested-cv-cluster-resampling"),
        ("evaluation", "evaluation", "nested-cv-fold-random-states"),
    ]
