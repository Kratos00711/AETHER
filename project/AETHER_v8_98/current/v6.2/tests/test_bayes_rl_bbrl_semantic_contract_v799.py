import pytest
from aether_v6.bayes_rl_bbrl_semantic_contract_v799 import SCHEMA, validate_semantic_record

def record(method="SBOSS"):
 d={"schema":SCHEMA,"method":method,"seed":7,"case_id":"fixture-1","budget":100,"action_count":3,"state_count":5,"value_estimate":1.2,"policy_value":1.1,"decision_regret":.1}
 if method=="SBOSS": d["posterior_mass_sum"]=1.0
 return d

def test_valid_method_contracts():
 for m in ("BEB-KN","SBOSS","BFS3/FSSS"): assert validate_semantic_record(record(m))["valid"]

def test_missing_method_metric_rejected():
 d=record(); del d["posterior_mass_sum"]
 with pytest.raises(ValueError,match="posterior_mass_sum"): validate_semantic_record(d)

def test_bad_posterior_rejected():
 d=record(); d["posterior_mass_sum"]=.8
 with pytest.raises(ValueError,match="sum to one"): validate_semantic_record(d)

@pytest.mark.parametrize("field,value",[("seed",-1),("budget",0),("action_count",-1),("state_count",True)])
def test_invalid_counts_rejected(field,value):
 d=record(); d[field]=value
 with pytest.raises(ValueError): validate_semantic_record(d)

def test_nonfinite_metric_rejected():
 d=record(); d["value_estimate"]=float("nan")
 with pytest.raises(ValueError): validate_semantic_record(d)

def test_negative_regret_rejected():
 d=record(); d["decision_regret"]=-1
 with pytest.raises(ValueError): validate_semantic_record(d)
