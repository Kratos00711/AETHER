import pytest
from aether_v6.bayes_rl_bbrl_semantic_contract_v802 import validate_extended_record

def base(method="BEB-KN"):
    return {"method":method,"value_estimate":1.0,"policy_value":0.8,"decision_regret":0.2,"budget":100}

def test_valid_basic(): assert validate_extended_record(base())["valid"]
def test_rejects_nan():
    x=base(); x["value_estimate"]=float("nan")
    with pytest.raises(ValueError): validate_extended_record(x)
def test_rejects_budget_overrun():
    x=base(); x["computation"]={"budget_used":101}
    with pytest.raises(ValueError): validate_extended_record(x)
def test_rejects_invalid_action_distribution():
    x=base(); x["action_probabilities"]=[0.2,0.2]
    with pytest.raises(ValueError): validate_extended_record(x)
def test_sboss_checks_each_posterior_row():
    x=base("SBOSS"); x["posterior_row_sums"]=[1.0,0.8]
    with pytest.raises(ValueError): validate_extended_record(x)
def test_bfs3_bounds_order():
    x=base("BFS3/FSSS"); x.update(lower_value_bound=2,upper_value_bound=1)
    with pytest.raises(ValueError): validate_extended_record(x)
def test_discount_factor_domain():
    x=base(); x["discount_factor"]=1.0
    with pytest.raises(ValueError): validate_extended_record(x)
