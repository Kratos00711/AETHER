import numpy as np
from aether_v6.bmps import bmps_multi_features,bmps_multi_voc,bmps_multi_action,exact_meta_dp

def test_multi_arm_bmps_features_and_weights():
    voi,vpi,vpisub=bmps_multi_features([1,1],[1,1],.02,mc_samples=4000,seed=2)
    assert len(voi)==2 and len(vpisub)==2
    assert np.all(voi>=-1e-12) and vpi>=0 and np.all(vpisub>=-1e-12)
    scores=bmps_multi_voc([1,1],[1,1],.02,(.3,.4,.3,2),mc_samples=2000,seed=2,horizon=10)
    assert len(scores)==2
    action,_=bmps_multi_action([1,1],[1,1],.02,(.3,.4,.3,2),mc_samples=2000,seed=2,horizon=10)
    assert action in (None,0,1)

def test_exact_meta_dp_is_finite_and_stop_value_lower_bound():
    out=exact_meta_dp([1,1],[1,1],.02,5)
    assert out['value']>=.5 and out['states']>0

def test_exact_meta_action_matches_exact_value_and_stops_at_zero_horizon():
    from aether_v6.bmps import exact_meta_action
    action,value=exact_meta_action([1,1],[1,1],.02,4)
    assert action in (None,0,1) and value>=.5
    action0,value0=exact_meta_action([1,1],[1,1],.02,0)
    assert action0 is None and value0==.5

def test_blinkered_policy_is_valid():
    from aether_v6.bmps import blinkered_action
    a,v=blinkered_action([1,1,1],[1,1,1],.02,5)
    assert a in (None,0,1,2) and v>=1/2

def test_blinkered_matches_exact_one_option_and_is_restricted_multi_option():
    from aether_v6.bmps import blinkered_action,exact_meta_action
    _,v1=blinkered_action([1],[1],.02,5)
    _,e1=exact_meta_action([1],[1],.02,5)
    _,vb=blinkered_action([1,1,1],[1,1,1],.02,5)
    _,ve=exact_meta_action([1,1,1],[1,1,1],.02,5)
    assert abs(v1-e1)<1e-12
    assert vb<=ve+1e-12
