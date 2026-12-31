import numpy as np
import pytest

from aether_v6.gaussian_kg_policy_v760 import (
    IndependentNormalBelief,
    choose_gaussian_kg_action,
    run_gaussian_kg_episode,
)
from aether_v6.gaussian_kg_reference_v756 import gaussian_kg_indices


def test_independent_normal_observation_matches_conjugate_update():
    belief = IndependentNormalBelief(np.array([0.2, -0.1]), np.array([0.4, 0.8]), 0.3)
    updated = belief.observe(1, 0.7)
    expected_v = 0.8 * 0.3 / (0.8 + 0.3)
    expected_m = -0.1 + 0.8 / 1.1 * (0.7 + 0.1)
    assert updated.mean[0] == pytest.approx(0.2)
    assert updated.variance[0] == pytest.approx(0.4)
    assert updated.mean[1] == pytest.approx(expected_m)
    assert updated.variance[1] == pytest.approx(expected_v)


def test_gaussian_kg_policy_uses_source_index_and_stable_tie_break():
    belief = IndependentNormalBelief(np.array([0.0, 0.1, -0.2]), np.array([0.2, 0.8, 0.5]), 0.3)
    action, indices = choose_gaussian_kg_action(belief)
    np.testing.assert_allclose(indices, gaussian_kg_indices(belief.mean, belief.variance, 0.3))
    assert action == int(np.argmax(indices))


def test_two_alternative_kg_selects_larger_posterior_variance():
    # Frazier-Powell-Dayanik's two-alternative persistence result: choose the
    # alternative with the largest posterior variance; ties choose index 0.
    cases = [
        ([0.0, 1.0], [0.2, 0.8]),
        ([0.2, -0.3], [0.8, 0.2]),
        ([2.0, 2.0], [0.4, 0.5]),
    ]
    for means, variances in cases:
        belief = IndependentNormalBelief(np.array(means), np.array(variances), 0.3)
        action, _ = choose_gaussian_kg_action(belief)
        assert action == int(np.argmax(variances))


def test_development_episode_is_reproducible_and_terminal_cost_bounded():
    a = run_gaussian_kg_episode(42, "kg", arms=4, horizon=12)
    b = run_gaussian_kg_episode(42, "kg", arms=4, horizon=12)
    assert a == b
    assert len(a["choices"]) == 12
    assert a["terminal_opportunity_cost"] >= 0
    assert a["classification"].startswith("DEVELOPMENT_ONLY")


def test_policies_share_same_latent_world_and_observation_stream_by_seed():
    kg = run_gaussian_kg_episode(71, "kg", arms=3, horizon=8)
    greedy = run_gaussian_kg_episode(71, "posterior_mean", arms=3, horizon=8)
    assert kg["seed"] == greedy["seed"]
    assert kg["latent_world_sha256"] == greedy["latent_world_sha256"]
    assert kg["arms"] == greedy["arms"]
    assert kg["horizon"] == greedy["horizon"]


@pytest.mark.parametrize("bad", [0.0, -1.0, float("nan")])
def test_belief_rejects_invalid_observation_noise(bad):
    with pytest.raises(ValueError):
        IndependentNormalBelief(np.array([0., 1.]), np.array([1., 1.]), bad)
