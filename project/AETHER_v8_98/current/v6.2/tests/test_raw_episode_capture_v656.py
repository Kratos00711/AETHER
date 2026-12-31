import gzip
import hashlib
import json
from pathlib import Path

import numpy as np
import pytest

from aether_v6.bandit_tree import BanditTreeConfig, StochasticBanditTree
from aether_v6.uct_policy_evaluation import evaluate_fixed_first_action
from aether_v6.raw_episode_capture_v656 import (
    SCHEMA_VERSION,
    evaluate_fixed_first_action_with_episode_records,
    validate_episode_record,
    write_episode_records_jsonl_gz,
)


def make_env():
    return StochasticBanditTree(
        BanditTreeConfig(depth=3, correct_transition_probability=1.0),
        np.arange(8, dtype=float),
    )


def record(replicate, episode, *, exo_hash=None, reward=1.0):
    pair = "3|correlated_gaussian|world-01|leaf-0"
    return {
        "schema_version": SCHEMA_VERSION,
        "experiment_id": "dev-capture-fixture",
        "dataset_role": "development",
        "source_checkpoint_manifest_sha256": "a" * 64,
        "environment_config_sha256": "b" * 64,
        "depth": 3,
        "reward_model": "correlated_gaussian",
        "source_world_id": "world-01",
        "exploration": 0.5,
        "replicate": replicate,
        "leaf_id": "leaf-0",
        "policy_id": f"{pair}|0.5|{replicate}",
        "policy_sha256": ("c" if replicate == 0 else "d") * 64,
        "evaluation_stream_id": pair,
        "pairing_block_id": pair,
        "evaluation_seed": 649000000,
        "rng_bit_generator": "PCG64",
        "rng_library_version": "numpy-test",
        "exogenous_draws_sha256": exo_hash or ("e" * 64),
        "episode_index": episode,
        "terminal_arm_index": 1,
        "terminal_reward": reward,
    }


def test_episode_record_evaluator_matches_legacy_summary_and_preserves_rewards():
    env = make_env()
    u = np.full((5, 2), 0.25)
    z = np.asarray([0.0, 1.0, -1.0, 0.5, -0.5])
    old = evaluate_fixed_first_action(env, "0", "LEFT", {"00": "RIGHT"}, u, z)
    new = evaluate_fixed_first_action_with_episode_records(env, "0", "LEFT", {"00": "RIGHT"}, u, z)
    assert new["mean_reward"] == pytest.approx(old["mean_reward"])
    assert new["standard_error"] == pytest.approx(old["standard_error"])
    assert new["terminal_arm_indices"] == old["terminal_arm_indices"]
    assert len(new["episode_rewards"]) == 5
    assert np.mean(new["episode_rewards"]) == pytest.approx(new["mean_reward"])


def test_stream_writer_writes_gzip_jsonl_and_manifest(tmp_path):
    rows = [record(rep, ep) for rep in (0, 1) for ep in range(2)]
    path = tmp_path / "episodes.jsonl.gz"
    manifest = write_episode_records_jsonl_gz(
        iter(rows), path, expected_records=4,
        expected_episodes_per_policy=2,
        expected_policies_per_pairing_block=2,
    )
    loaded = [json.loads(line) for line in gzip.open(path, "rt", encoding="utf-8")]
    assert len(loaded) == 4
    assert manifest["record_count"] == 4
    assert manifest["compressed_sha256"] == hashlib.sha256(path.read_bytes()).hexdigest()
    assert (tmp_path / "episodes.jsonl.gz.manifest.json").exists()


def test_duplicate_episode_identity_rejected_atomically(tmp_path):
    path = tmp_path / "episodes.jsonl.gz"
    row = record(0, 0)
    with pytest.raises(ValueError, match="duplicate episode record"):
        write_episode_records_jsonl_gz([row, row], path)
    assert not path.exists()


def test_pairing_requires_identical_exogenous_stream_provenance(tmp_path):
    rows = [record(0, 0), record(1, 0, exo_hash="f" * 64)]
    with pytest.raises(ValueError, match="inconsistent exogenous stream"):
        write_episode_records_jsonl_gz(rows, tmp_path / "bad.jsonl.gz")


def test_expected_episode_coverage_is_enforced(tmp_path):
    with pytest.raises(ValueError, match="coverage incomplete"):
        write_episode_records_jsonl_gz(
            [record(0, 0), record(0, 2)], tmp_path / "gap.jsonl.gz",
            expected_episodes_per_policy=3,
        )


def test_policy_id_must_match_condition_world_leaf_and_replicate():
    row = record(0, 0)
    row["policy_id"] = "wrong-policy"
    with pytest.raises(ValueError, match="policy_id does not match"):
        validate_episode_record(row)


def test_invalid_hash_and_dataset_role_are_rejected():
    row = record(0, 0)
    row["policy_sha256"] = "not-a-hash"
    with pytest.raises(ValueError, match="SHA-256"):
        validate_episode_record(row)
    row = record(0, 0)
    row["dataset_role"] = "confirmatory-ish"
    with pytest.raises(ValueError, match="dataset_role"):
        validate_episode_record(row)


def test_paired_policy_coverage_count_is_enforced(tmp_path):
    rows = [record(0, ep) for ep in range(2)]
    with pytest.raises(ValueError, match="paired policy coverage mismatch"):
        write_episode_records_jsonl_gz(
            rows, tmp_path / "coverage.jsonl.gz",
            expected_policies_per_pairing_block=2,
        )


def test_one_artifact_cannot_mix_development_and_confirmatory_roles(tmp_path):
    first = record(0, 0)
    second = record(1, 0)
    second["dataset_role"] = "confirmatory"
    with pytest.raises(ValueError, match="cannot mix experiment, dataset role"):
        write_episode_records_jsonl_gz([first, second], tmp_path / "mixed.jsonl.gz")


def test_raw_artifact_writer_refuses_to_overwrite(tmp_path):
    path = tmp_path / "immutable.jsonl.gz"
    write_episode_records_jsonl_gz([record(0, 0)], path)
    with pytest.raises(FileExistsError, match="refusing to overwrite"):
        write_episode_records_jsonl_gz([record(0, 0)], path)
