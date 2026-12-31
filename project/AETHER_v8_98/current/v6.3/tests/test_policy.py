from aether_v6.policy import MetaActionValue, choose_meta_action

def test_compute_and_information_are_separate_meta_actions():
    c=MetaActionValue('COMPUTE','rcomp',.2,.1)
    p=MetaActionValue('PROBE','evpi',.3,.2)
    name,chosen=choose_meta_action([c,p],cost_price=1.0,evpi_cap=.4)
    assert name=='COMPUTE' and chosen.component=='rcomp'

def test_stops_when_no_marginal_value_covers_cost():
    assert choose_meta_action([MetaActionValue('COMPUTE','rcomp',.01,.1)],cost_price=.2)[0]=='ACT'


def test_router_rejects_invalid_or_over_cap_component_reductions():
    import math
    import pytest

    with pytest.raises(ValueError):
        choose_meta_action([MetaActionValue('COMPUTE', 'rcomp', math.nan, .1)])
    with pytest.raises(ValueError):
        choose_meta_action([MetaActionValue('PROBE', 'evpi', .5, .1)], evpi_cap=.4)


def test_router_does_not_choose_nonpositive_expected_reduction():
    name, chosen = choose_meta_action(
        [MetaActionValue('COMPUTE', 'rcomp', -.1, .01)], cost_price=0.0
    )
    assert name == 'ACT'
    assert chosen is None
