import pytest

from aether_v6.bayes_rl_bfs3_conformance_v783 import BFS3FSSSSharedBoundsAgentV783
from aether_v6.bayes_rl_reference_baselines_v774 import BFS3Config, DirichletTabularPosterior


def test_v783_fsss_uses_configured_depth_after_root_transition():
    posterior = DirichletTabularPosterior(
        [[[1000000.0, 0.000001]], [[0.000001, 1000000.0]]],
        [[[0.0, 0.0]], [[0.0, 1.0]]],
    )
    agent = BFS3FSSSSharedBoundsAgentV783(
        posterior, BFS3Config(K=2, C=1, depth=3, gamma=0.9, max_fsss_nodes=100)
    )
    action = agent.plan(0, seed=17)
    assert action == 0
    assert agent.last_diagnostics["fsss_max_expanded_level"] == 2
    assert agent.last_diagnostics["fsss_calls"] == 1
    assert agent.last_diagnostics["fsss_bound_updates_total"] > 0
    assert agent.last_diagnostics["author_cpp_parity"] is False


def test_v783_creates_independent_fsss_tree_per_root_successor_sample():
    posterior = DirichletTabularPosterior(
        [[[1.0, 1.0], [1.0, 1.0]], [[1.0, 1.0], [1.0, 1.0]]],
        [[[0.0, 1.0], [1.0, 0.0]], [[0.0, 0.0], [0.0, 0.0]]],
    )
    agent = BFS3FSSSSharedBoundsAgentV783(
        posterior, BFS3Config(K=2, C=3, depth=2, gamma=0.9, max_fsss_nodes=100)
    )
    action = agent.plan(0, seed=29)
    assert action in (0, 1)
    assert agent.last_diagnostics["fsss_calls"] == 2 * 3
    assert agent.last_diagnostics["fsss_invocation_scope"] == "independent tree per root successor sample"


def test_v783_rejects_invalid_state_and_seed():
    posterior = DirichletTabularPosterior([[[1.0]]], [[[0.0]]])
    agent = BFS3FSSSSharedBoundsAgentV783(posterior, BFS3Config(K=1, C=1, depth=1))
    with pytest.raises(ValueError, match="invalid state"):
        agent.plan(True, seed=0)
    with pytest.raises(ValueError, match="seed"):
        agent.plan(0, seed=-1)


def test_v783_node_cap_is_reported_not_hidden():
    posterior = DirichletTabularPosterior([[[1.0]]], [[[1.0]]])
    agent = BFS3FSSSSharedBoundsAgentV783(
        posterior, BFS3Config(K=3, C=1, depth=5, gamma=0.9, max_fsss_nodes=1)
    )
    agent.plan(0, seed=7)
    assert agent.last_diagnostics["fsss_node_cap_hit_any"] is True


def test_v783_paired_harness_runs_both_versions_on_identical_mdp_fingerprints():
    from aether_v6.bayes_rl_fdm_benchmarks_v779 import benchmark_pair
    from aether_v6.bayes_rl_fdm_protocol_v780 import FDMDevelopmentProtocol
    from aether_v6.bayes_rl_fdm_bfs3_protocol_v783 import run_bfs3_version_pair_v783

    prior, test = benchmark_pair("gc", "accurate")
    pair = run_bfs3_version_pair_v783(
        prior, test,
        {
            "bfs3_v782": {"K": 1, "C": 1, "depth": 1, "max_fsss_nodes": 20},
            "bfs3_v783": {"K": 1, "C": 1, "depth": 1, "max_fsss_nodes": 20},
        },
        FDMDevelopmentProtocol(n_mdps=2, horizon=2, gamma=0.95,
                              mdp_seed_base=78310, trajectory_seed_base=98310),
    )
    a = pair["runs"]["bfs3_v782"]["episodes"]
    b = pair["runs"]["bfs3_v783"]["episodes"]
    assert [x["test_mdp_sha256"] for x in a] == [x["test_mdp_sha256"] for x in b]
    assert pair["status"] == "DEVELOPMENT_ONLY_NOT_CONFIRMATORY"
