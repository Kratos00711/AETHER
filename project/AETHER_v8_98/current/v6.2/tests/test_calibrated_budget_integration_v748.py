from pathlib import Path
from aether_v6.local_calibration_loader_v748 import load_local_work_conversion_model
from aether_v6.budget_objective_contract_v742 import BudgetEvidence, compare_budget_evidence

ARTIFACT=Path(__file__).parents[1]/'diagnostics'/'LOCAL_NATIVE_WORK_CALIBRATION_v746.json'

def test_calibrated_native_units_convert_only_under_matching_provenance():
    m=load_local_work_conversion_model(ARTIFACT)
    u1='bamcp_root_simulations'; u2='voc_leaf_computations'
    n1=3.0; n2=m.convert(u1,n1)/dict(m.factors)[u2]
    c1=m.convert(u1,n1); c2=m.convert(u2,n2)
    left=BudgetEvidence('joint_cap',u1,n1,c1,m.model_id,c1,m.hardware_fingerprint,'perf_counter_ns',m.workload_fingerprint)
    right=BudgetEvidence('joint_cap',u2,n2,c2,m.model_id,c2,m.hardware_fingerprint,'perf_counter_ns',m.workload_fingerprint)
    ok,reasons=compare_budget_evidence(left,right,conversion_model=m)
    assert ok, reasons
    assert abs(c1-c2)<1e-12
