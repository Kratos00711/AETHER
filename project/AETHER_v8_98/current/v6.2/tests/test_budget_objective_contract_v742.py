import pytest
from aether_v6.budget_objective_contract_v742 import ObjectiveSpec, WorkConversionModel, BudgetEvidence, compare_objectives, compare_budget_evidence
H='a'*64

def obj(**kw):
    d=dict(objective_id='expected_return',outcome_field='return',direction='maximize',evaluation_unit='episode',aggregation='mean',terminal_decision_rule='argmax_posterior_mean',test_seed_manifest_sha256=H); d.update(kw); return ObjectiveSpec(**d)
def ev(unit,count,converted=None,model=None,hw='hw1'):
    return BudgetEvidence('equal_simulation',unit,count,converted,model,1.0,hw,'perf_counter_ns','workloadA')

def test_objective_matching_is_exact():
    assert compare_objectives(obj(),obj())[0]
    ok,reasons=compare_objectives(obj(),obj(direction='minimize'))
    assert not ok and 'DIRECTION_MISMATCH' in reasons

def test_native_work_conversion_requires_identical_calibration_provenance():
    model=WorkConversionModel('cal-v1','reference_ops',(('arm_draw',2.0),('search_sim',5.0)),H,'hw1','workloadA')
    assert model.convert('arm_draw',10)==20
    left=ev('arm_draw',10,20,'cal-v1'); right=ev('search_sim',4,20,'cal-v1')
    assert compare_budget_evidence(left,right,conversion_model=model)[0]
    bad=ev('search_sim',4,20,'cal-v1',hw='hw2')
    ok,reasons=compare_budget_evidence(left,bad,conversion_model=model)
    assert not ok and 'CONVERSION_HARDWARE_MISMATCH' in reasons

def test_heterogeneous_native_units_fail_closed_without_conversion():
    ok,reasons=compare_budget_evidence(ev('arm_draw',10),ev('search_sim',10))
    assert not ok and 'NO_SHARED_CONVERSION_MODEL' in reasons


def test_joint_cap_requires_a_calibrated_conversion_model_even_for_same_native_unit():
    left=BudgetEvidence('joint_cap','arm_draw',10,20,'cal-v1',1.0,'hw1','perf_counter_ns','workloadA')
    right=BudgetEvidence('joint_cap','arm_draw',10,20,'cal-v1',1.0,'hw1','perf_counter_ns','workloadA')
    ok,reasons=compare_budget_evidence(left,right)
    assert not ok and 'NO_SHARED_CONVERSION_MODEL' in reasons

def test_equal_wallclock_rejects_different_benchmark_workloads_even_on_same_hardware():
    left=BudgetEvidence('equal_wallclock','wall_seconds',1,None,None,1.0,'hw1','perf_counter_ns','worlds-A')
    right=BudgetEvidence('equal_wallclock','wall_seconds',1,None,None,1.0,'hw1','perf_counter_ns','worlds-B')
    ok,reasons=compare_budget_evidence(left,right)
    assert not ok and 'WORKLOAD_FINGERPRINT_MISMATCH' in reasons
