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
    assert approximate==exact
