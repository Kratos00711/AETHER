from __future__ import annotations

import numpy as np
import pytest

from aether_v6.bandit_experiment import run_bandit_episode
from aether_v6.bandit_pipeline_v681_v682 import (
    make_bandit_execution_context,
    run_bandit_comparator_episode,
)


@pytest.mark.parametrize("method", ["greedy", "thompson", "kg", "ids", "vids"])
def test_instrumented_bandit_episode_matches_legacy_semantics(method):
    expected = run_bandit_episode(
        1701, method, arms=3, horizon=7, prior=(2.0, 2.0), ids_samples=128
    )
    actual, assembled = run_bandit_comparator_episode(
        1701, method, arms=3, horizon=7, prior=(2.0, 2.0), ids_samples=128
    )
    assert actual == expected
    record = assembled.record
    assert record.method_id == f"bandit_{method}"
    assert record.test_episodes == 1
    assert record.inference_actions == 7
    assert record.environment_seconds is not None and record.environment_seconds > 0
    assert record.inference_seconds is not None and record.inference_seconds > 0
    assert record.scoring_seconds is not None and record.scoring_seconds >= 0
    assert record.setup_seconds is not None and record.setup_seconds > 0
    assert record.test_seconds is not None and record.test_seconds > 0
    assert record.end_to_end_wall_seconds >= sum(
        getattr(record, field) or 0.0 for field in (
            "setup_seconds", "inference_seconds", "environment_seconds",
            "scoring_seconds", "test_seconds"
        )
    ) - 1e-6
    assert assembled.unallocated_wall_seconds >= 0
    expected_draws = (
        128 * 3 if method in {"ids", "vids"}
        else 3 if method == "thompson" else 0
    )
    assert record.posterior_mc_draws == expected_draws * 7
    expected_native_unit = {
        "greedy": "greedy_posterior_mean_arm_evaluations",
        "thompson": "thompson_posterior_arm_draws",
        "kg": "kg_exact_arm_evaluations",
        "ids": "ids_posterior_arm_draws",
        "vids": "ids_posterior_arm_draws",
    }[method]
    assert record.native_work_unit == expected_native_unit
    assert record.native_work_count == (
        128 * 3 * 7 if method in {"ids", "vids"}
        else 3 * 7
    )
    assert len([p for p in assembled.phases if p.name == "inference"]) == 7
    assert len([p for p in assembled.phases if p.name == "environment"]) == 7


def test_bandit_context_rejects_seed_mismatch():
    context = make_bandit_execution_context(
        seed=5, arms=3, horizon=4, prior=(2.0, 2.0)
    )
    with pytest.raises(ValueError, match="algorithm_seed"):
        run_bandit_comparator_episode(6, "greedy", context=context, arms=3, horizon=4)


def test_bandit_context_hashes_are_valid_sha256():
    context = make_bandit_execution_context(
        seed=5, arms=3, horizon=4, prior=(2.0, 2.0)
    )
    assert len(context.test_seed_manifest_sha256) == 64
    assert len(context.evaluation_world_manifest_sha256) == 64
