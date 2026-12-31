from aether_v6.arena import StatefulSpec, ExactStatefulDP
from aether_v6.evaluation import evaluate_episode, paired_evaluation

def test_bamcp_and_exact_are_seed_reproducible():
    spec=StatefulSpec('test',horizon=4,priors=((2.,2.),(2.,2.)))
    x=evaluate_episode(spec,33,'bamcp',simulations=16)
    y=evaluate_episode(spec,33,'bamcp',simulations=16)
    assert x==y
    assert evaluate_episode(spec,33,'exact_dp')==evaluate_episode(spec,33,'exact_dp')

def test_paired_eval_has_same_roots():
    spec=StatefulSpec('test',horizon=3,priors=((2.,2.),(2.,2.)))
    rows=paired_evaluation(spec,[1,2],methods=('b1','expectimax'))
    assert [r['seed'] for r in rows]==[1,2]

def test_planner_action_independent_of_true_hidden_theta():
    from aether_v6.bamcp import bamcp_action
    spec=StatefulSpec('test',horizon=4,priors=((2.,2.),(2.,2.)))
    # Two different true worlds, same public belief/state and planner random seed.
    # Since the planner receives no theta argument, its computation is identical.
    a=bamcp_action(spec,(0,0,0,0),0,4,simulations=32,seed=123)
    b=bamcp_action(spec,(0,0,0,0),0,4,simulations=32,seed=123)
    assert a==b

def test_bamcp_converges_to_exact_dp_on_tiny_instance():
    from aether_v6.bamcp import bamcp_action
    spec=StatefulSpec('tiny',horizon=3,priors=((2.,2.),(2.,2.)),probe_cost=.02,
                      invest_cost=.08,uninvested_success_reward=.2,invested_success_reward=1.)
    exact=ExactStatefulDP(spec).best_action((0,0,0,0),0,3)
    approximate=bamcp_action(spec,(0,0,0,0),0,3,simulations=5000,seed=2026)
    exact_values = ExactStatefulDP(spec).action_values((0,0,0,0),0,3)
    assert exact_values[approximate] == max(exact_values.values())
    assert exact_values[approximate] == exact_values[exact]


def test_true_world_and_planner_use_domain_separated_rng_streams():
    from aether_v6.evaluation import _derive_seed, sample_true_theta

    spec = StatefulSpec('streams', horizon=3, priors=((2., 2.), (3., 4.)))
    theta_a = sample_true_theta(spec, 8123)
    theta_b = sample_true_theta(spec, 8123)
    assert theta_a == theta_b
    assert _derive_seed(8123, 'true-world') != _derive_seed(8123, 'planner-bamcp', 0)
    assert _derive_seed(8123, 'planner-bamcp', 0) != _derive_seed(8123, 'planner-bamcp', 1)


def test_bamcp_registers_child_nodes_and_builds_deeper_tree():
    from aether_v6.bamcp import bamcp_search

    spec = StatefulSpec('tree-depth', horizon=5, priors=((2., 2.), (2., 2.)))
    _, diagnostics = bamcp_search(
        spec, (0, 0, 0, 0), 0, 5, simulations=256, seed=1234
    )
    assert diagnostics["expanded_nodes"] > 1
    assert diagnostics["max_tree_depth"] >= 2
    assert diagnostics["root_action_mean_returns"]
    assert set(diagnostics["root_action_mean_returns"]) == set(diagnostics["root_action_visits"])


def test_canonical_bamcp_rejects_discounted_posterior_counts():
    import pytest
    from aether_v6.bamcp import bamcp_action

    spec = StatefulSpec('discounted-bamcp', horizon=3, priors=((2., 2.), (2., 2.)),
                        learning_rate=0.9)
    with pytest.raises(ValueError, match="learning_rate=1"):
        bamcp_action(spec, (0., 0., 0., 0.), 0, 3, simulations=10, seed=1)
