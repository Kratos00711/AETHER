from aether_v6.bayes_rl_fdm_benchmarks_v779 import benchmark_pair
from aether_v6.bayes_rl_fdm_protocol_v780 import FDMDevelopmentProtocol, run_fdm_development


def test_development_protocol_reports_separate_seeds_and_timing():
    prior, test = benchmark_pair('gc', 'accurate')
    result = run_fdm_development(prior, test, 'beb_kn', {'beta': 0.5}, FDMDevelopmentProtocol(n_mdps=2, horizon=5, gamma=0.9, mdp_seed_base=10, trajectory_seed_base=20))
    assert result['status'] == 'DEVELOPMENT_ONLY_NOT_CONFIRMATORY'
    assert len(result['episodes']) == 2
    assert [x['mdp_seed'] for x in result['episodes']] == [10, 11]
    assert [x['trajectory_seed'] for x in result['episodes']] == [20, 21]
    assert result['offline_initialization_seconds'] >= 0
    assert all(x['posterior_reset_seconds'] >= 0 for x in result['episodes'])
    assert result['mean_online_decision_seconds'] >= 0


def test_sboss_and_bfs3_run_through_fdm_posterior_adapter():
    prior, test = benchmark_pair('gc', 'inaccurate')
    sboss = run_fdm_development(prior, test, 'sboss', {'epsilon': 0.5, 'delta': 1.0, 'max_samples_per_row': 20}, FDMDevelopmentProtocol(n_mdps=1, horizon=2))
    bfs3 = run_fdm_development(prior, test, 'bfs3', {'K': 2, 'C': 2, 'depth': 2, 'max_fsss_nodes': 100}, FDMDevelopmentProtocol(n_mdps=1, horizon=2))
    assert len(sboss['episodes']) == len(bfs3['episodes']) == 1
    assert sboss['status'] == bfs3['status'] == 'DEVELOPMENT_ONLY_NOT_CONFIRMATORY'
