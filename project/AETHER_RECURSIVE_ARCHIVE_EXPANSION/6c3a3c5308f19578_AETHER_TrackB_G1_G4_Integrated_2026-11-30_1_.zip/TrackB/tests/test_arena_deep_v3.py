
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from triage_b.arena_deep_v3 import (
    Project, GraphSpec, Action, initial_state, legal_actions, transition,
    exact_bayes_adaptive_dp, exhaustive_policy_value, simulate_episode
)

def tiny_spec():
    return GraphSpec(
        agent_id="tiny",
        horizon=3,
        priors=((2.0,2.0),),
        projects=(
            Project("foundation",0,(),0.1,0.4,cost=0.02),
            Project("upgrade",0,(0,),0.2,0.8,cost=0.03,synergy_bonus=0.25),
        ),
        probe_cost=0.01,
        stake=1.0,
    )

def brute_force_opt(spec, state=None, t=None):
    if state is None: state=initial_state(spec)
    if t is None: t=spec.horizon
    if t==0:return 0.0
    best=0.0
    for a in legal_actions(spec,state):
        c=a.index if a.kind=="probe" else spec.projects[a.index].context
        counts=state[0]
        alpha,beta=spec.priors[c]
        p=(alpha+counts[2*c])/(alpha+beta+counts[2*c]+counts[2*c+1])
        s0,r0=transition(spec,state,a,0)
        s1,r1=transition(spec,state,a,1)
        q=(1-p)*(r0+brute_force_opt(spec,s0,t-1))+p*(r1+brute_force_opt(spec,s1,t-1))
        best=max(best,q)
    return best

def test_exact_dp_matches_unmemoized_exhaustive_optimum():
    spec=tiny_spec()
    value,_,policy=exact_bayes_adaptive_dp(spec)
    assert abs(value-brute_force_opt(spec))<1e-12
    assert abs(value-exhaustive_policy_value(spec,policy))<1e-12

def test_dependency_graph_blocks_upgrade_until_foundation():
    spec=tiny_spec()
    actions=legal_actions(spec,initial_state(spec))
    assert Action("build",1) not in actions
    s,_=transition(spec,initial_state(spec),Action("build",0),1)
    assert Action("build",1) in legal_actions(spec,s)

def test_project_graph_rejects_cycles():
    import pytest
    with pytest.raises(ValueError,match="cycle"):
        GraphSpec("cycle",2,((1,1),),(
            Project("a",0,(1,),1,1),
            Project("b",0,(0,),1,1),
        ))

def test_simulator_policy_api_has_no_latent_parameter_argument():
    import inspect
    spec=tiny_spec()
    _,_,policy=exact_bayes_adaptive_dp(spec)
    assert len(inspect.signature(policy).parameters)==2
    # The true parameter is supplied only to the simulator wrapper.
    result=simulate_episode(spec,(0.8,),policy,123)
    assert isinstance(result,float)

def test_simulator_deterministic_for_same_seed():
    spec=tiny_spec()
    _,_,policy=exact_bayes_adaptive_dp(spec)
    assert simulate_episode(spec,(0.7,),policy,99)==simulate_episode(spec,(0.7,),policy,99)


def test_full_depth_expectimax_matches_bayes_adaptive_optimum():
    from triage_b.arena_deep_v3 import depth_limited_expectimax_policy, exact_policy_value_under_prior
    spec=tiny_spec()
    optimum,_,_=exact_bayes_adaptive_dp(spec)
    full_depth=depth_limited_expectimax_policy(spec,spec.horizon)
    assert abs(exact_policy_value_under_prior(spec,full_depth)-optimum)<1e-12

def test_clustered_full_episode_mc_agrees_with_exact_policy_value():
    from triage_b.arena_deep_v3 import evaluate_policy_mc, exact_policy_value_under_prior
    spec=tiny_spec()
    _,_,policy=exact_bayes_adaptive_dp(spec)
    exact=exact_policy_value_under_prior(spec,policy)
    estimate=evaluate_policy_mc(spec,policy,n_worlds=2500,episodes_per_world=3,seed=20261130)
    assert abs(estimate["mean"]-exact)<0.04
    assert estimate["n_worlds"]==2500
