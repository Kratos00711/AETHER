import pytest
from aether_v6.budget_objective_contract_v742 import ObjectiveSpec,BudgetEvidence
from aether_v6.matched_comparison_contract_v751 import MatchedComparisonContract,compare_matched_contracts
H='a'*64; P='b'*64; S='c'*64

def _contract(cid, *, protocol=P, workload='w1', stage='development_only', objective='reward'):
    obj=ObjectiveSpec('arena-return',objective,'maximize','episode','mean','terminal-v1',S)
    budget=BudgetEvidence('equal_wallclock','seconds',0,None,None,1.0,'hw','perf_counter',workload)
    return MatchedComparisonContract(cid,H,protocol,stage,obj,budget)

def test_matched_contract_accepts_same_development_objective_protocol_and_budget():
    ok,reasons=compare_matched_contracts(_contract('method-a'),_contract('method-b'))
    assert ok and not reasons

def test_matched_contract_rejects_protocol_objective_and_workload_mismatch():
    ok,reasons=compare_matched_contracts(_contract('a'),_contract('b',protocol='d'*64,workload='w2',objective='regret'))
    assert not ok
    assert {'RUN_PROTOCOL_MISMATCH','OUTCOME_FIELD_MISMATCH','WORKLOAD_FINGERPRINT_MISMATCH'} <= set(reasons)

def test_matched_contract_refuses_confirmatory_stage():
    with pytest.raises(ValueError,match='development_only'):
        _contract('a',stage='confirmatory').validate()
