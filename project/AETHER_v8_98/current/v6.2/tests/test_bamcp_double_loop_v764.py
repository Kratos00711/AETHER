import math
import pytest

from aether_v6.bamcp_double_loop_v764 import (
    ACTION_A, ACTION_B, DIRICHLET_COMPONENT_ALPHA, DoubleLoopSpec,
    LazyRootSampledModel, STATE_COUNT, dirichlet_parameters,
    initial_transition_counts, legal_actions, posterior_predictive,
    transition_reward, true_step, validate_source_domain,
)


def test_source_domain_has_nine_states_two_actions_and_correct_reward_loops():
    result = validate_source_domain()
    assert result["source_graph_checks"] == "PASS"
    assert result["right_loop_reward_per_5_steps"] == 1.0
    assert result["left_loop_reward_per_5_steps"] == 2.0
    assert DoubleLoopSpec().gamma == .95
    assert DoubleLoopSpec().environment_steps == 1000


def test_true_transition_table_matches_figure_action_semantics():
    assert true_step(0, ACTION_A) == (1, 0.0)
    assert true_step(0, ACTION_B) == (5, 0.0)
    assert true_step(1, ACTION_B) == (2, 0.0)
    assert true_step(5, ACTION_A) == (0, 0.0)
    assert true_step(5, ACTION_B) == (6, 0.0)
    assert true_step(8, ACTION_A) == (0, 2.0)
    assert true_step(4, ACTION_B) == (0, 1.0)
    assert legal_actions(0) == (ACTION_A, ACTION_B)


def test_source_prior_is_independent_symmetric_dirichlet_alpha_one_over_n():
    params = dirichlet_parameters()
    assert len(params) == 9
    assert all(len(s) == 2 for s in params)
    assert all(len(row) == 9 for s in params for row in s)
    assert all(x == 1 / 9 for s in params for row in s for x in row)
    assert all(math.isclose(math.fsum(row), 1.0) for s in params for row in s)


def test_collapsed_predictive_is_uniform_before_observations_and_updates_correctly():
    counts = [list([0] * 9) for _ in range(18)]
    nested = tuple(tuple(tuple(counts[s * 2 + a]) for a in range(2)) for s in range(9))
    p = posterior_predictive(nested, 0, ACTION_A)
    assert all(math.isclose(x, 1 / 9) for x in p)
    counts[0][1] = 3
    nested = tuple(tuple(tuple(counts[s * 2 + a]) for a in range(2)) for s in range(9))
    p = posterior_predictive(nested, 0, ACTION_A)
    assert math.isclose(p[1], (1 / 9 + 3) / 4)
    assert math.isclose(math.fsum(p), 1.0)


def test_lazy_root_sample_caches_one_transition_row_per_state_action():
    model = LazyRootSampledModel(seed=7)
    first = model.row(0, ACTION_A)
    assert model.sampled_rows == 1
    assert model.row(0, ACTION_A) is first
    assert model.sampled_rows == 1
    model.row(0, ACTION_B)
    assert model.sampled_rows == 2
    assert model.cached_row_keys == ((0, ACTION_A), (0, ACTION_B))
    assert all(x >= 0 for x in first)
    assert math.isclose(math.fsum(first), 1.0)


def test_fresh_root_sampled_models_are_seed_addressable_and_distinct():
    a = LazyRootSampledModel(seed=11).row(0, ACTION_A)
    b = LazyRootSampledModel(seed=11).row(0, ACTION_A)
    c = LazyRootSampledModel(seed=12).row(0, ACTION_A)
    assert a == b
    assert a != c


def test_reward_function_only_rewards_the_two_loop_closures():
    assert transition_reward(4, ACTION_A, 0) == 1.0
    assert transition_reward(8, ACTION_B, 0) == 2.0
    assert transition_reward(5, ACTION_A, 0) == 0.0
    assert transition_reward(0, ACTION_A, 1) == 0.0
    assert transition_reward(4, ACTION_A, 3) == 1.0


@pytest.mark.parametrize("state", [-1, 9, True, 1.5])
def test_invalid_state_rejected(state):
    with pytest.raises(ValueError):
        true_step(state, ACTION_A)


@pytest.mark.parametrize("action", [-1, 2, True, 0.5])
def test_invalid_action_rejected(action):
    with pytest.raises(ValueError):
        true_step(0, action)


def test_invalid_transition_count_shape_and_values_rejected():
    with pytest.raises(ValueError):
        dirichlet_parameters(((0,),))
    bad = [[[[0] * 9 for _ in range(2)] for _ in range(9)]][0]
    bad[0][0][0] = -1
    with pytest.raises(ValueError):
        dirichlet_parameters(bad)


def test_prior_component_alpha_constant_is_one_ninth():
    assert DIRICHLET_COMPONENT_ALPHA == 1 / STATE_COUNT


def test_lazy_model_rejects_invalid_dirichlet_component_alpha():
    with pytest.raises(ValueError):
        LazyRootSampledModel(seed=1, alpha=0)
