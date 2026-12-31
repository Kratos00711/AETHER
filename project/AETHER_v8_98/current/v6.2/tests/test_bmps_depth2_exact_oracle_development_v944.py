from tools.run_bmps_depth2_oracle_development_v944 import evaluate_grid


def test_depth_two_candidate_matches_exact_oracle_at_two_step_horizon():
    result = evaluate_grid()
    summary = result["summary"]

    assert result["classification"] == "DEVELOPMENT_ONLY_DETERMINISTIC_SYNTHETIC_NOT_PROTOCOL_APPROVAL"
    assert result["seed_generation"] == "none; deterministic state grid"
    assert summary["cells"] == 1640
    assert summary["depth2_matches_exact_when_horizon_is_two"] is True
    assert summary["within_oracle_optimal_set_count"] >= summary["action_agreements"]
    assert summary["cells_with_multiple_exact_optimal_actions"] >= 0
    assert 0.0 <= summary["action_agreement_fraction"] <= 1.0
    assert summary["max_exact_decision_regret"] >= 0.0
