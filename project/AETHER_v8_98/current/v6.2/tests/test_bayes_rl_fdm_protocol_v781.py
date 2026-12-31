import pytest

from aether_v6.bayes_rl_fdm_benchmarks_v779 import benchmark_pair, generalised_chain
from aether_v6.bayes_rl_fdm_protocol_v780 import FDMDevelopmentProtocol
from aether_v6.bayes_rl_fdm_protocol_v781 import (
    benchmark_truncation_horizon,
    benchmark_trajectory_steps,
    run_fdm_development_v781,
    run_fdm_paired_development,
    validate_prior_test_pair,
)


def test_prior_test_pair_requires_known_rewards_and_initial_state_to_match():
    prior, test = benchmark_pair("gc", "inaccurate")
    validate_prior_test_pair(prior, test)
    altered_rewards = [list(map(list, state)) for state in test.rewards]
    altered_rewards[0][0][0] += 1
    class DifferentRewards:
        n_states = test.n_states
        n_actions = test.n_actions
        rewards = tuple(tuple(tuple(row) for row in state) for state in altered_rewards)
        initial_state = test.initial_state
    with pytest.raises(ValueError, match="reward tensor"):
        validate_prior_test_pair(prior, DifferentRewards())
    class DifferentStart:
        n_states = test.n_states
        n_actions = test.n_actions
        rewards = test.rewards
        initial_state = 1
    with pytest.raises(ValueError, match="initial state"):
        validate_prior_test_pair(prior, DifferentStart())


def test_paired_suite_attaches_identical_test_mdp_fingerprints():
    prior, test = benchmark_pair("gc", "inaccurate")
    protocol = FDMDevelopmentProtocol(n_mdps=2, horizon=3, gamma=0.9, mdp_seed_base=91, trajectory_seed_base=17)
    result = run_fdm_paired_development(
        prior, test,
        {"beb_kn": {"beta": 0.5}, "sboss": {"epsilon": 0.5, "delta": 1.0, "max_samples_per_row": 20}},
        protocol,
    )
    assert result["status"] == "DEVELOPMENT_ONLY_NOT_CONFIRMATORY"
    assert result["runs"]["beb_kn"]["episodes"][0]["test_mdp_sha256"] == result["runs"]["sboss"]["episodes"][0]["test_mdp_sha256"]
    assert result["paired_test_mdp_sha256"] == [e["test_mdp_sha256"] for e in result["runs"]["beb_kn"]["episodes"]]


def test_v781_single_run_records_pair_ids_and_nonconformance_explicitly():
    prior, test = benchmark_pair("gc", "accurate")
    result = run_fdm_development_v781(prior, test, "beb_kn", {"beta": 0.5}, FDMDevelopmentProtocol(n_mdps=1, horizon=2))
    episode = result["episodes"][0]
    assert len(episode["test_mdp_sha256"]) == 64
    assert episode["pair_id"].startswith("GENERALIZED_CHAIN:")
    assert result["protocol_conformance"]["offline_training_on_prior"] is False


def test_bbrl_paper_horizon_formula_and_validation():
    assert benchmark_truncation_horizon(0.95, 10.0, 0.01) == 193
    assert benchmark_trajectory_steps(0.95, 10.0, 0.01) == 194
    assert benchmark_truncation_horizon(0.95, 10.0, 1000.0) == 0
    assert benchmark_trajectory_steps(0.95, 10.0, 1000.0) == 1
    with pytest.raises(ValueError): benchmark_truncation_horizon(1.0, 10.0)
    with pytest.raises(ValueError): benchmark_truncation_horizon(0.95, 0.0)
