import pytest

from aether_v6.bayes_rl_fdm_benchmarks_v779 import (
    benchmark_pair,
    generalised_chain,
    generalised_double_loop,
    grid_distribution,
)


@pytest.mark.parametrize(
    "builder,n_states,n_actions",
    [
        (generalised_chain, 5, 3),
        (generalised_double_loop, 9, 2),
        (grid_distribution, 25, 4),
    ],
)
def test_bbrl_fdm_dimensions_and_valid_rows(builder, n_states, n_actions):
    dist = builder()
    assert (dist.n_states, dist.n_actions, dist.initial_state) == (n_states, n_actions, 0)
    for state_rows in dist.transition_concentrations:
        assert len(state_rows) == n_actions
        for row in state_rows:
            assert len(row) == n_states
            assert sum(row) > 0


def test_generalised_chain_appendix_b_concentrations_and_rewards():
    d = generalised_chain()
    assert d.transition_concentrations[0][0] == (1, 1, 0, 0, 0)
    assert d.transition_concentrations[3][2] == (1, 0, 0, 0, 1)
    assert d.transition_concentrations[4][1] == (1, 1, 0, 0, 1)
    assert d.rewards[0][0] == (2, 0, 0, 0, 10)
    assert d.rewards[4][2] == (2, 0, 0, 0, 10)


def test_generalised_double_loop_appendix_b_concentrations_and_rewards():
    d = generalised_double_loop()
    assert d.transition_concentrations[0][0] == (0, 1, 0, 0, 0, 1, 0, 0, 0)
    assert d.transition_concentrations[7][1] == (1, 0, 0, 0, 0, 0, 0, 0, 1)
    assert d.rewards[4][0][0] == 1
    assert d.rewards[8][1][0] == 2


def test_grid_goal_edges_reset_and_reward_and_goal_is_not_entered():
    d = grid_distribution()
    # (4,5), down -> state 1; (5,4), right -> state 1.
    state_45 = 5 * 3 + 4
    state_54 = 5 * 4 + 3
    assert d.transition_concentrations[state_45][1][0] == 1
    assert d.rewards[state_45][1][0] == 10
    assert d.transition_concentrations[state_54][3][0] == 1
    assert d.rewards[state_54][3][0] == 10
    # Goal state 25 has no incoming transition from the two goal-adjacent edges.
    assert d.transition_concentrations[state_45][1][24] == 0
    assert d.transition_concentrations[state_54][3][24] == 0


def test_inaccurate_prior_is_uniform_but_test_distribution_is_structured():
    prior, test = benchmark_pair("GDL", "inaccurate")
    assert prior.name.endswith("_UNIFORM_INACCURATE_PRIOR")
    assert all(x == 1 for rows in prior.transition_concentrations for row in rows for x in row)
    assert test.transition_concentrations[1][0] == (0, 0, 1, 0, 0, 0, 0, 0, 0)
    assert prior.rewards == test.rewards


def test_accurate_prior_and_test_distribution_are_identical():
    prior, test = benchmark_pair("grid", "accurate")
    assert prior == test


def test_dirichlet_sampling_is_deterministic_and_respects_zero_support():
    d = generalised_chain()
    first = d.sample_transition_model(123)
    second = d.sample_transition_model(123)
    assert first == second
    assert first[0][0][2:] == (0.0, 0.0, 0.0)
    assert sum(first[0][0]) == pytest.approx(1.0)


def test_invalid_benchmark_and_prior_case_rejected():
    with pytest.raises(ValueError):
        benchmark_pair("not-a-task")
    with pytest.raises(ValueError):
        benchmark_pair("gc", "unknown")
