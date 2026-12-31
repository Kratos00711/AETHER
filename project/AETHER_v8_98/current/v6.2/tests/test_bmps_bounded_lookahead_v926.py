import pytest
from aether_v6.bmps_bounded_lookahead_v926 import choose_bounded_lookahead_action
from aether_v6.bmps_horizon_aware_reference_v925 import choose_horizon_aware_reference_action


def test_depth_one_matches_exact_one_computation_reference():
    for a,b,c in [([1,1],[1,1],.02), ([3,1],[1,3],.01), ([2,2,1],[1,2,3],.05)]:
        got=choose_bounded_lookahead_action(a,b,c,1,lookahead_depth=3)
        ref=choose_horizon_aware_reference_action(a,b,c,1)
        assert got['action'] == ref['action']
        assert got['bounded_value'] == pytest.approx(ref['bellman_value'])


def test_depth_at_least_remaining_matches_exact_reference_on_small_states():
    for remaining in (0,1,2,3):
        got=choose_bounded_lookahead_action([1,1],[1,1],.02,remaining,lookahead_depth=5)
        ref=choose_horizon_aware_reference_action([1,1],[1,1],.02,remaining)
        assert got['action'] == ref['action']
        assert got['bounded_value'] == pytest.approx(ref['bellman_value'])


def test_depth_is_capped_by_remaining():
    got=choose_bounded_lookahead_action([1,1],[1,1],.02,1,lookahead_depth=9)
    assert got['lookahead_depth_used'] == 1


@pytest.mark.parametrize('kwargs',[{'remaining':-1},{'remaining':1.5},{'remaining':True},{'lookahead_depth':0},{'max_states':0}])
def test_invalid_inputs_fail_closed(kwargs):
    args={'remaining':2}
    args.update(kwargs)
    with pytest.raises(ValueError):
        choose_bounded_lookahead_action([1,1],[1,1],.02,**args)
