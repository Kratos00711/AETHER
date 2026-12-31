from aether_v6.arena import StatefulSpec
from aether_v6.bamcp import bamcp_search
from aether_v6.bamcp_exact_reference_v749 import exact_bayes_adaptive_arena_reference


def test_bamcp_best_root_estimate_agrees_with_independent_exact_tiny_oracle():
    spec=StatefulSpec('bamcp-oracle-v749',3,((2.,2.),(3.,2.)),
        probe_batch_size=1,probe_cost=.03,invest_cost=.08,
        uninvested_success_reward=.2,invested_success_reward=1.)
    root=(0.,0.,0.,0.)
    oracle=exact_bayes_adaptive_arena_reference(spec,root,0,3)
    action,diag=bamcp_search(spec,root,0,3,simulations=20000,seed=11)
    key=(action.kind,action.context)
    assert action == oracle['root_action']
    assert abs(diag['root_action_mean_returns'][f'{key[0]}:{key[1]}']-oracle['action_values'][key]) < .04
    assert diag['root_visits']==20000


def test_independent_oracle_matches_known_zero_horizon_and_single_action_value():
    spec=StatefulSpec('bamcp-oracle-boundary',2,((2.,2.),(2.,2.)),probe_batch_size=1)
    zero=exact_bayes_adaptive_arena_reference(spec,(0,0,0,0),0,0)
    assert zero['value']==0 and zero['action_values']=={}
    one=exact_bayes_adaptive_arena_reference(spec,(0,0,0,0),0,1)
    assert abs(one['action_values'][('harvest',0)]-.1)<1e-12
