import pytest
from aether_v6.bmps_bounded_lookahead_v926 import choose_bounded_lookahead_action
from aether_v6.bmps_horizon_aware_reference_v925 import choose_horizon_aware_reference_action

@pytest.mark.parametrize('depth',[1,2,3,5])
def test_lookahead_value_never_exceeds_exact_oracle(depth):
    for a,b,c,h in [([1,1],[1,1],.02,4),([2,2,1],[1,2,3],.005,5),([8,2],[2,8],.05,3)]:
        approx=choose_bounded_lookahead_action(a,b,c,h,lookahead_depth=depth)
        exact=choose_horizon_aware_reference_action(a,b,c,h)
        assert approx['bounded_value'] <= exact['bellman_value'] + 1e-12

def test_full_remaining_depth_matches_exact_value_and_action():
    for a,b,c,h in [([1,1],[1,1],.02,4),([2,2,1],[1,2,3],.005,5),([8,2],[2,8],.05,3)]:
        approx=choose_bounded_lookahead_action(a,b,c,h,lookahead_depth=h)
        exact=choose_horizon_aware_reference_action(a,b,c,h)
        assert approx['action']==exact['action']
        assert approx['bounded_value']==pytest.approx(exact['bellman_value'])

def test_depth_one_is_one_step_truncation():
    out=choose_bounded_lookahead_action([1,1],[1,1],.02,5,lookahead_depth=1)
    assert out['lookahead_depth_used']==1
    assert out['states_expanded'] > 0
