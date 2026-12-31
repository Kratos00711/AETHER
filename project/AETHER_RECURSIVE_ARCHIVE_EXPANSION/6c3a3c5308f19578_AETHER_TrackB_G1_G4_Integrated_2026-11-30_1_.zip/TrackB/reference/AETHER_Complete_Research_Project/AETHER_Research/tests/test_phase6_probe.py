from __future__ import annotations

import numpy as np
import pytest

from aether.envs.t1_repeated_game import T1Config
from aether.oracles.t1_dp import T1ExactDP
from triage.planners import bamcp_action, probe_decision


def test_probe_is_act_when_no_future_reuse():
    cfg = T1Config(horizon=4)
    result = probe_decision(cfg, remaining_decisions=3, h_eff_scale=0.0,
                            n_models=256, seed=7)
    assert result.route == "ACT"
    assert result.action == int(np.argmax(result.posterior_mean_q))
    assert all(x.h_eff == 0.0 for x in result.probe_values)


def test_probe_uses_positive_information_value_when_reuse_is_high():
    cfg = T1Config(horizon=6)
    result = probe_decision(cfg, remaining_decisions=5, h_eff_scale=4.0,
                            n_models=2048, seed=11)
    assert result.current_evpi >= 0.0
    assert max(x.probe_value for x in result.probe_values) > 0.0
    assert result.route == "PROBE"


def test_probe_reports_ess_and_conjugate_fallback():
    cfg = T1Config(horizon=5)
    result = probe_decision(cfg, remaining_decisions=4, n_models=128,
                            min_ess_fraction=1.0, seed=13)
    assert len(result.probe_values) == 3
    assert all(len(x.ess_by_response) == 3 for x in result.probe_values)
    assert all(x.fallback_resamples >= 1 for x in result.probe_values)
    assert all(np.isfinite(x.expected_evpi_after) for x in result.probe_values)


def test_probe_rejects_invalid_h_eff_and_counts():
    cfg = T1Config(horizon=3)
    with pytest.raises(ValueError):
        probe_decision(cfg, remaining_decisions=3, h_eff_scale=-1)
    with pytest.raises(ValueError):
        probe_decision(cfg, counts=(0,) * 8, remaining_decisions=3)


def test_bamcp_is_deterministic_legal_and_respects_budget():
    cfg = T1Config(horizon=4)
    first = bamcp_action(cfg, remaining_decisions=4, simulations=96, seed=17)
    second = bamcp_action(cfg, remaining_decisions=4, simulations=96, seed=17)
    assert first == second
    assert first.action in range(3)
    assert first.simulations == 96
    assert sum(first.root_visits) == 96


def test_bamcp_and_probe_accept_reached_t1_belief_states():
    cfg = T1Config(horizon=4)
    counts = (2, 0, 0, 0, 1, 0, 0, 0, 0)
    probe = probe_decision(cfg, counts, remaining_decisions=0, n_models=128, seed=19)
    bamcp = bamcp_action(cfg, counts, remaining_decisions=1, simulations=64, seed=19)
    assert probe.action in range(3)
    assert bamcp.action in range(3)


def test_probe_regret_reference_is_available_from_exact_dp():
    cfg = T1Config(horizon=4)
    oracle = T1ExactDP(cfg)
    assert oracle.solve().first_action in range(3)
    assert np.isfinite(oracle.value((0,) * 9, 4))


def test_ess_fallback_triggers_below_the_master_plan_quarter_threshold():
    cfg = T1Config(horizon=5, prior=(0.05, 1.0, 1.0))
    result = probe_decision(cfg, remaining_decisions=4, n_models=512, seed=0)
    assert all(item.fallback_resamples >= 1 for item in result.probe_values)
    assert all(min(item.ess_by_response) < 512 / 4 for item in result.probe_values)


def test_h_eff_is_capped_by_remaining_decisions():
    cfg = T1Config(horizon=6)
    result = probe_decision(cfg, remaining_decisions=3, h_eff_scale=10.0,
                            n_models=128, seed=23)
    assert all(item.h_eff <= 3.0 for item in result.probe_values)


def test_probe_never_fires_when_no_future_decisions_remain():
    cfg = T1Config(horizon=1)
    result = probe_decision(cfg, remaining_decisions=0, h_eff_scale=100.0,
                            n_models=128, seed=29)
    assert result.route == "ACT"
    assert all(item.h_eff == 0.0 for item in result.probe_values)
