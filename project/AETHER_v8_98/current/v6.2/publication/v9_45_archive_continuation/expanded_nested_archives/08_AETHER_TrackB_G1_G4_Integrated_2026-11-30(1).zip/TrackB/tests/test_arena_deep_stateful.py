import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from triage_b.arena_deep_stateful import StatefulSpec, StatefulArena, ExactStatefulDP, b1_action, Action, depth_d_expectimax_action, legal_actions
from triage_b.posterior_sampling_stateful import estimate_root_action_value, posterior_sampled_action


def spec(h=4):
    return StatefulSpec('stateful-test',h,((1.,1.),(1.,1.)),1.,.02,.10,.20,1.00)


def test_delayed_investment_makes_myopic_b1_suboptimal():
    s=spec(4); counts=(0,0,0,0)
    myopic=b1_action(s,counts,0,4)
    optimal=ExactStatefulDP(s).best_action(counts,0,4)
    assert myopic.kind=='harvest'
    assert optimal.kind=='invest'


def test_probe_and_invest_are_explicit_stateful_actions():
    s=spec(4); env=StatefulArena(s,12,theta=(.2,.8))
    _,r,_=env.step(Action('probe',1))
    assert r==-s.probe_cost
    assert sum(env.counts)==1
    _,r,_=env.step(Action('invest',1))
    assert r==-s.invest_cost
    assert env.invested==2


def test_exact_expectimax_converges_to_exact_dp_at_full_depth():
    s=spec(3); c=(0,0,0,0)
    dp=ExactStatefulDP(s)
    a=depth_d_expectimax_action(s,c,0,3,3)
    assert a==dp.best_action(c,0,3)


def test_stateful_posterior_sampled_estimator_is_deterministic_and_private():
    s=spec(3); c=(0,0,0,0); root=Action('invest',0)
    a=estimate_root_action_value(s,c,0,3,root,trajectories=12,seed=31)
    b=estimate_root_action_value(s,c,0,3,root,trajectories=12,seed=31)
    assert a==b and a['n']==12


def test_stateful_posterior_sampled_planner_returns_legal_action():
    s=spec(3)
    a=posterior_sampled_action(s,(0,0,0,0),0,3,trajectories_per_action=8,seed=3)
    assert a in (Action('probe',0),Action('invest',0),Action('harvest',0),
                 Action('probe',1),Action('invest',1),Action('harvest',1))


def test_agent_seed_streams_are_stable_and_distinct():
    from triage_b.arena_deep_stateful import derive_agent_seed
    assert derive_agent_seed(123,'a') == derive_agent_seed(123,'a')
    assert derive_agent_seed(123,'a') != derive_agent_seed(123,'b')


def test_posterior_sampled_planner_can_choose_delayed_action_over_b1():
    s=spec(4); counts=(0,0,0,0)
    greedy=b1_action(s,counts,0,4)
    simulated=posterior_sampled_action(s,counts,0,4,trajectories_per_action=128,seed=0)
    assert greedy.kind=='harvest'
    assert simulated.kind=='invest'


def test_stateful_planner_api_has_no_hidden_theta_input():
    import inspect
    from triage_b.posterior_sampling_stateful import estimate_root_action_value, posterior_sampled_action
    assert 'theta' not in inspect.signature(estimate_root_action_value).parameters
    assert 'theta' not in inspect.signature(posterior_sampled_action).parameters


def test_learning_rate_is_declared_and_updates_fractional_posterior_counts():
    s=StatefulSpec('lr-test',2,((1.,1.),(1.,1.)),learning_rate=.5)
    env=StatefulArena(s,9,theta=(1.,0.))
    env.step(Action('probe',0))
    assert env.counts[0] == .5
    assert env.spec.learning_rate == .5


def test_learning_rate_outside_unit_interval_is_rejected():
    import pytest
    with pytest.raises(ValueError):
        StatefulSpec('bad-lr',2,((1.,1.),(1.,1.)),learning_rate=1.1)


def test_success_observation_updates_success_pseudocount_and_raises_mean():
    from triage_b.arena_deep_stateful import transition, posterior_mean
    s=StatefulSpec('success-index',2,((1.,1.),(1.,1.)),learning_rate=1.0)
    state,_=transition(s,((0.,0.,0.,0.),0),Action('probe',0),1)
    assert state[0] == (1.,0.,0.,0.)
    assert posterior_mean(s,state[0],0) == 2/3


def test_failure_observation_updates_failure_pseudocount_and_lowers_mean():
    from triage_b.arena_deep_stateful import transition, posterior_mean
    s=StatefulSpec('failure-index',2,((1.,1.),(1.,1.)),learning_rate=1.0)
    state,_=transition(s,((0.,0.,0.,0.),0),Action('probe',0),0)
    assert state[0] == (0.,1.,0.,0.)
    assert posterior_mean(s,state[0],0) == 1/3


def test_root_sampled_mcts_returns_legal_deterministic_action():
    from triage_b.posterior_sampling_stateful import root_sampled_mcts_action
    s=spec(4); c=(0,0,0,0)
    a=root_sampled_mcts_action(s,c,0,4,simulations=64,seed=19,exploration=1.0)
    b=root_sampled_mcts_action(s,c,0,4,simulations=64,seed=19,exploration=1.0)
    assert a==b and a in legal_actions(s,0)

def test_root_sampled_mcts_does_not_accept_true_theta():
    import inspect
    from triage_b.posterior_sampling_stateful import root_sampled_mcts_action
    assert 'theta' not in inspect.signature(root_sampled_mcts_action).parameters
