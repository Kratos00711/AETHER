import pytest
from aether_v6.bmps import exact_meta_dp, run_meta_episode, run_bmps_multi_episode, run_episode


def test_exact_dp_interprets_h_as_total_actions_with_final_stop():
    h1 = exact_meta_dp([1, 1], [1, 1], 0.0, 1)
    assert h1['value'] == 0.5
    assert h1['max_computations'] == 0
    assert h1['total_horizon'] == 1

    h2 = exact_meta_dp([1, 1], [1, 1], 0.0, 2)
    # One computation is possible; zero-cost observation has positive value.
    assert h2['value'] > h1['value']
    assert h2['max_computations'] == 1


@pytest.mark.parametrize('horizon,expected_max', [(1, 0), (2, 1), (5, 4)])
def test_full_deliberation_baseline_respects_mandatory_final_stop(horizon, expected_max):
    _, n, _ = run_meta_episode(13, 'full', arms=2, horizon=horizon, cost=0.0)
    assert n == expected_max


def test_bmps_multi_episode_never_exceeds_h_minus_one_computations():
    # Full-deliberation policy is tested through the shared episode evaluator;
    # BMPS itself may stop earlier, but the hard upper bound is h-1.
    _, n, _ = run_bmps_multi_episode(17, (1/3, 1/3, 1/3, 1.0),
                                     arms=2, horizon=4, cost=1e-8,
                                     mc_samples=256)
    assert 0 <= n <= 3


def test_one_parameter_episode_horizon_one_forces_immediate_prediction():
    score, n = run_episode(19, (0.5, 1.0), horizon=1, cost=0.0)
    assert n == 0
    assert score in (-1.0, 1.0)


@pytest.mark.parametrize('bad_horizon', [0, -1, 1.5])
def test_paper_episode_horizon_must_be_positive_integer(bad_horizon):
    with pytest.raises(ValueError):
        run_meta_episode(1, 'full', horizon=bad_horizon)
