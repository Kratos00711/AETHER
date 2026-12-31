from aether_v6.arena import StatefulSpec, ExactStatefulDP, StatefulArena, legal_actions

def test_environment_hides_theta_and_dp_returns_finite_value():
    spec=StatefulSpec('tiny', horizon=3, priors=((2.,2.),(2.,2.)),
                      probe_cost=.02, invest_cost=.1,
                      uninvested_success_reward=.2, invested_success_reward=1.)
    env=StatefulArena(spec,seed=17)
    assert not hasattr(env, 'public_theta')
    dp=ExactStatefulDP(spec)
    out=dp.solve()
    assert 0 <= out['value'] <= 3.6
    assert out['states'] > 0
    assert dp.best_action(env.counts,env.invested,3) in legal_actions(spec,env.invested)
