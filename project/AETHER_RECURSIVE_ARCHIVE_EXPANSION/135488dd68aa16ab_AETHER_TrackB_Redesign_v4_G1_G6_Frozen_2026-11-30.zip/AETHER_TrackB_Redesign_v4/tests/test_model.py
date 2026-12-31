from aether_v4.model import (
    exact_reference_values, exact_metalevel_value, exact_depth_limited_value,
    SingleProjectState, posterior_high, incremental_terminal_value,
    adaptive_stopping_policy,
)


def test_exact_reference_decomposition_closes():
    r = exact_reference_values()
    assert abs(r["value_full_plan"] - 0.7402) < 1e-12
    assert abs(r["evpi"] - 0.2598) < 1e-12
    assert abs(r["r_comp_b1"] - 0.2402) < 1e-12
    assert abs(r["decomposition_closure"]) < 1e-12


def test_multi_step_horizon_is_required():
    assert abs(exact_depth_limited_value(1) - 0.5) < 1e-12
    assert abs(exact_depth_limited_value(2) - 0.5) < 1e-12
    assert abs(exact_depth_limited_value(3) - 0.7402) < 1e-12


def test_posterior_and_stopping_threshold():
    assert posterior_high(True) == 0.95
    assert abs(posterior_high(False) - 0.05) < 1e-12
    assert incremental_terminal_value(0.95) > 2 * 0.03
    assert incremental_terminal_value(0.05) < 2 * 0.03
    assert adaptive_stopping_policy(True) is True
    assert adaptive_stopping_policy(False) is False


def test_bellman_state_with_screen_and_remaining_diagnostics():
    state = SingleProjectState(True, True, 0)
    assert abs(exact_metalevel_value(state, 2) - 0.9562) < 1e-12
