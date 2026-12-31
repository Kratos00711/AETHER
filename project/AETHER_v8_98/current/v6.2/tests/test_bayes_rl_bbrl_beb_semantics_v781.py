from aether_v6.bayes_rl_bbrl_beb_semantics_v781 import assessment


def test_bbrl_beb_assessment_keeps_zero_count_blocker_explicit():
    item = assessment()
    assert item.bonus_expression == "beta / c_<s,a,s'>^(t)"
    assert "observed" in item.count_definition
    assert item.zero_count_case == "undefined in the pseudocode and prose"
    assert item.implementation_status == "BLOCKED_ZERO_COUNT_SEMANTICS_UNRESOLVED"
