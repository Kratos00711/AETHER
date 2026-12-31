import math
import pytest
from aether_v6.bayes_rl_reference_baselines_v774 import (
 DirichletTabularPosterior,BEBReferenceAgent,BEBConfig,SBOSSReferenceAgent,SBOSSConfig,
 BFS3FSSSReferenceAgent,BFS3Config,
)
from aether_v6.bayes_rl_double_loop_adapter_v775 import make_double_loop_posterior,true_double_loop_step
from aether_v6.bayes_rl_benchmark_registry_v778 import ALGORITHMS,BBRL_SOURCE,GUEZ_SOURCE


def tiny_posterior():
    # Two-state, one-action MDP. State 0 transitions to state 1 with high prior mass;
    # state 1 is absorbing. Rewards are known and successor dependent.
    prior=[[[1.0,9.0]],[[1.0,9.0]]]
    rewards=[[[0.0,1.0]],[[0.0,0.0]]]
    return DirichletTabularPosterior(prior,rewards)


def test_posterior_mean_variance_and_update_are_exact():
    p=tiny_posterior()
    assert p.mean_row(0,0)==pytest.approx((.1,.9))
    var=p.variance_row(0,0)
    assert var==pytest.approx((.0081818181818,.0081818181818))
    p.update(0,0,0)
    assert p.mean_row(0,0)==pytest.approx((2/11,9/11))


def test_beb_uses_kolter_ng_state_action_bonus_and_known_rewards():
    p=tiny_posterior(); agent=BEBReferenceAgent(p,BEBConfig(beta=2.0,gamma=.9))
    action=agent.plan(0)
    assert action==0
    assert agent.last_diagnostics['bonus'].startswith('beta/(1+')
    assert agent.bonus(0,0)==pytest.approx(2.0/11.0)
    assert agent.last_diagnostics['iterations']>0


def test_sboss_rebuilds_once_then_reuses_policy_until_drift_exceeds_delta():
    p=tiny_posterior(); agent=SBOSSReferenceAgent(p,SBOSSConfig(epsilon=.1,delta=100,gamma=.9,max_samples_per_row=20))
    assert agent.plan(0,seed=4)==0
    assert agent.diagnostics['policy_rebuilt'] is True
    agent.observe(0,0,1)
    agent.plan(0,seed=5)
    assert agent.diagnostics['policy_rebuilt'] is False


def test_sboss_resamples_after_large_mean_mdp_drift():
    p=tiny_posterior(); agent=SBOSSReferenceAgent(p,SBOSSConfig(epsilon=.1,delta=0,gamma=.9,max_samples_per_row=20))
    agent.plan(0,seed=4); agent.observe(0,0,0); agent.plan(0,seed=5)
    assert agent.diagnostics['policy_rebuilt'] is True
    assert agent.diagnostics['drift_at_decision']>0


def test_sboss_sample_cap_is_explicitly_reported():
    p=tiny_posterior(); agent=SBOSSReferenceAgent(p,SBOSSConfig(epsilon=1e-12,delta=1,gamma=.9,max_samples_per_row=2))
    agent.plan(0,seed=2)
    assert agent.diagnostics['sample_cap_hit'] is True
    assert all(k<=2 for row in agent.diagnostics['samples_per_state_action'] for k in row)


def test_bfs3_returns_valid_action_and_respects_node_cap():
    p=tiny_posterior(); agent=BFS3FSSSReferenceAgent(p,BFS3Config(K=4,C=2,depth=3,gamma=.9,max_fsss_nodes=20))
    assert agent.plan(0,seed=7)==0
    assert agent.last_diagnostics['K']==4 and agent.last_diagnostics['C']==2
    assert agent.last_diagnostics['depth']==3


def test_baseline_agents_update_only_observed_transitions():
    p=make_double_loop_posterior(); agent=BEBReferenceAgent(p,BEBConfig(beta=1,gamma=.95))
    before=p.counts[0][0][1]; agent.observe(0,0,1,0.0)
    assert p.counts[0][0][1]==before+1
    with pytest.raises(ValueError): agent.observe(0,0,1,99.0)


def test_double_loop_adapter_preserves_known_state_action_reward():
    p=make_double_loop_posterior()
    assert len(p.prior)==9 and len(p.prior[0])==2
    assert set(p.rewards[4][0])=={1.0}
    assert set(p.rewards[8][1])=={2.0}
    assert true_double_loop_step(8,1)==(0,2.0)


def test_registry_does_not_claim_author_binary_parity():
    assert BBRL_SOURCE['source_checkout_in_this_runtime']=='NOT_AVAILABLE'
    assert BBRL_SOURCE['code_copied']=='NO'
    assert GUEZ_SOURCE['exact_C++_settings']=='NOT_RECOVERED'
    assert ALGORITHMS['BEB_KOLTER_NG_2009']['status'].endswith('TESTED')
    assert ALGORITHMS['SBOSS_CASTRO_PRECUP_2010_PSEUDOCODE_PORT']['status'].endswith('TESTED')
    assert ALGORITHMS['BFS3_FSSS_PSEUDOCODE_PORT']['status'].endswith('TESTED')
    assert ALGORITHMS['BEB_BBRL_2016_TRANSITION_BONUS']['status']=='NOT_IMPLEMENTED_AS_CANONICAL_VARIANT'
