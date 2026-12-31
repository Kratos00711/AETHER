from experiments.run_bamcp_double_loop_development_v767 import run


def test_bounded_double_loop_integration_smoke_tracks_all_real_steps():
    result = run(steps=40, simulations_per_decision=5, max_depth=12, seed=76701)
    assert result["environment_steps"] == 40
    assert result["posterior_transition_observations"] == 40
    assert result["action_counts"]["a"] + result["action_counts"]["b"] == 40
    assert result["classification"].startswith("DEVELOPMENT_INTEGRATION_SMOKE")
    assert result["planning_time_seconds"]["max"] >= 0
