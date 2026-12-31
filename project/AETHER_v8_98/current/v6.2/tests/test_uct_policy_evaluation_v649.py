import json
from pathlib import Path

import numpy as np
import pytest

from aether_v6.bandit_tree import BanditTreeConfig, StochasticBanditTree
from aether_v6.uct_policy_evaluation import evaluate_fixed_first_action


def make_env(depth=3, p=1.0):
    return StochasticBanditTree(
        BanditTreeConfig(depth=depth, correct_transition_probability=p),
        np.arange(2 ** depth, dtype=float),
    )


def test_fixed_first_action_evaluates_realized_reward_without_oracle_labels():
    env = make_env()
    uniforms = np.full((8, 2), 0.25)
    normals = np.zeros(8)
    result = evaluate_fixed_first_action(
        env, "0", "LEFT", {"00": "RIGHT"}, uniforms, normals
    )
    assert result["episodes"] == 8
    assert result["mean_reward"] == pytest.approx(1.0)
    assert result["standard_error"] == pytest.approx(0.0)
    assert result["terminal_arm_indices"] == [1] * 8


def test_policy_evaluation_uses_transition_draws_and_continuation_policy():
    env = make_env(p=0.5)
    uniforms = np.asarray([[0.1, 0.9], [0.9, 0.1], [0.1, 0.1], [0.9, 0.9]])
    normals = np.zeros(4)
    # First action LEFT: requested child for u<0.5, otherwise RIGHT.
    # At state 00 the continuation policy requests RIGHT.
    result = evaluate_fixed_first_action(
        env, "0", "LEFT", {"00": "RIGHT", "01": "LEFT"}, uniforms, normals
    )
    assert result["terminal_arm_indices"] == [0, 2, 1, 3]
    assert result["mean_reward"] == pytest.approx(np.mean([0, 2, 1, 3]))


def test_policy_evaluation_fails_closed_on_missing_continuation_action():
    env = make_env()
    with pytest.raises(ValueError, match="missing valid action"):
        evaluate_fixed_first_action(
            env, "0", "LEFT", {}, np.full((4, 2), 0.1), np.zeros(4)
        )


def test_policy_evaluation_rejects_invalid_random_streams():
    env = make_env()
    with pytest.raises(ValueError, match="transition_uniforms"):
        evaluate_fixed_first_action(
            env, "0", "LEFT", {"00": "LEFT"}, np.full((4, 1), 0.1), np.zeros(4)
        )


def test_v649_result_is_development_only_and_seed_disjoint():
    result_path = Path(__file__).resolve().parents[1] / "results/dev/uct_realized_return_external_outcome_v6_49.json"
    data = json.loads(result_path.read_text())
    assert data["classification"].startswith("development-only")
    assert data["design"]["no_new_uct_searches"] is True
    assert data["design"]["no_new_search_seed_manifest"] is True
    assert data["validation"]["evaluation_search_seed_overlap"] == 0
    assert data["validation"]["evaluation_seed_count"] == 1536
    assert data["validation"]["checkpoint_hashes_verified"] is True
    assert len(data["condition_results"]) == 12


def test_v649_uses_realized_reward_not_oracle_action_mismatch():
    result_path = Path(__file__).resolve().parents[1] / "results/dev/uct_realized_return_external_outcome_v6_49.json"
    data = json.loads(result_path.read_text())
    assert "realized terminal reward" in data["design"]["outcome"]
    assert "oracle_action_mismatch" not in data["design"]["outcome"]
    assert data["validation"]["all_cv_predictions_out_of_world"] is True


def test_v649_macro_interval_is_labeled_exploratory_and_conditional():
    result_path = Path(__file__).resolve().parents[1] / "results/dev/uct_realized_return_external_outcome_v6_49.json"
    data = json.loads(result_path.read_text())
    macro = data["macro_average_relative_rmse_reduction"]
    assert macro["status"].startswith("exploratory")
    assert macro["conditional_on_fitted_cv_models"] is True
    assert len(macro["paired_stratified_world_bootstrap_95_interval"]) == 2


def test_v649_reported_rmse_and_macro_statistics_reconstruct():
    result_path = Path(__file__).resolve().parents[1] / "results/dev/uct_realized_return_external_outcome_v6_49.json"
    data = json.loads(result_path.read_text())
    relative = []
    for cell in data["condition_results"]:
        baseline = cell["baseline_model"]["heldout_rmse"]
        extended = cell["extended_model"]["heldout_rmse"]
        delta = baseline - extended
        assert cell["rmse_improvement_baseline_minus_extended"] == pytest.approx(delta)
        assert cell["relative_rmse_reduction"] == pytest.approx(delta / baseline)
        relative.append(delta / baseline)
    assert data["macro_average_relative_rmse_reduction"]["equal_weighted_across_12_fixed_conditions"] == pytest.approx(np.mean(relative))
    assert data["validation"]["total_policy_evaluation_episodes"] == 36_864 * 512
