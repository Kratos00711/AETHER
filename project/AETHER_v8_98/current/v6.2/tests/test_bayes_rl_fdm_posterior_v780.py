import pytest
from aether_v6.bayes_rl_fdm_benchmarks_v779 import benchmark_pair, generalised_chain
from aether_v6.bayes_rl_fdm_posterior_v780 import FDMDirichletPosterior
from aether_v6.bayes_rl_reference_baselines_v774 import BEBConfig, BEBReferenceAgent


def test_structural_zero_support_survives_posterior_mean_sampling_and_updates():
    d = generalised_chain(); p = FDMDirichletPosterior.from_distribution(d)
    assert p.mean_row(0, 0) == (0.5, 0.5, 0.0, 0.0, 0.0)
    assert p.sample_row(0, 0, __import__('random').Random(7))[2:] == (0.0, 0.0, 0.0)
    p.update(0, 0, 1)
    assert p.mean_row(0, 0) == pytest.approx((1/3, 2/3, 0, 0, 0))
    with pytest.raises(ValueError): p.update(0, 0, 2)


def test_inaccurate_prior_has_full_support_and_accepts_any_successor():
    prior, _ = benchmark_pair('gc', 'inaccurate')
    p = FDMDirichletPosterior.from_distribution(prior)
    p.update(0, 0, 4)
    assert p.mean_row(0, 0)[4] == pytest.approx(2/6)


def test_reference_agent_accepts_fdm_posterior_with_structural_zeros():
    p = FDMDirichletPosterior.from_distribution(generalised_chain())
    agent = BEBReferenceAgent(p, BEBConfig(beta=0.5, gamma=0.9))
    assert 0 <= agent.plan(0) < p.n_actions


def test_clone_resets_counts_without_changing_prior():
    p = FDMDirichletPosterior.from_distribution(generalised_chain())
    p.update(0, 0, 0)
    q = p.clone()
    assert q.counts[0][0][0] == 1
    assert q.prior == p.prior
    assert q.mean_row(0, 0) == p.mean_row(0, 0)


def test_rejects_invalid_counts_and_boolean_indices():
    d = generalised_chain()
    bad_counts = [[[0]*5 for _ in range(3)] for _ in range(5)]
    bad_counts[0][0][2] = 1  # state 3 is structurally impossible from (state 1, action 1)
    with pytest.raises(ValueError): FDMDirichletPosterior(d.transition_concentrations, d.rewards, counts=bad_counts)
    p = FDMDirichletPosterior.from_distribution(d)
    with pytest.raises(ValueError): p.update(True, 0, 0)
