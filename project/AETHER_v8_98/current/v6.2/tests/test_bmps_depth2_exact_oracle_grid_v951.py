from tools.run_bmps_depth2_exact_oracle_grid_v951 import run

def test_k4_k5_depth2_grid_matches_exact_oracle_on_fixed_states(tmp_path):
    result = run(tmp_path)
    assert result["classification"] == "deterministic_synthetic_development_only_not_confirmatory"
    assert result["design"]["rows"] == 168
    for arms in ("4", "5"):
        summary = result["summary"][arms]
        assert summary["n"] == 84
        assert summary["oracle_action_agreement"] == 1.0
        assert summary["within_optimal_set"] == 1.0
        assert summary["max_regret"] == 0.0
