"""Completed ResourceRecord contract identity fixtures for all seven families (v7.32)."""
import hashlib
import pytest
from aether_v6.bmps_resource_accounting_v664 import ResourceRecord
from aether_v6.comparator_eligibility_v714 import ComparatorEligibilitySpec, audit_lifecycle_phase_measurements, lifecycle_coverage_for
from aether_v6.comparator_panel_audit_v727 import audit_contract_record
from aether_v6.evaluation_contract_v719 import build_preregistration_contract
H=lambda x: hashlib.sha256(x.encode()).hexdigest()
IDENTITY=dict(condition_id="condition-1",test_seed_block="heldout-block-1",test_seed_manifest_sha256=H("seed-manifest"),software_fingerprint="software-v1",algorithm_seed=19)
CASES=[("bandit","bandit_greedy","greedy_posterior_mean_arm_evaluations",{"native_work_count":3}),
("voc","voc_static","voc_leaf_computations",{"native_work_count":3,"inference_actions":3}),
("bmps","bmps_multi","bmps_posterior_arm_draws",{"native_work_count":3,"posterior_mc_draws":3}),
("bamcp","bamcp_root_sampled_uct","bamcp_root_simulations",{"native_work_count":3,"search_simulations":3}),
("uct","finite_horizon_uct","finite_horizon_uct_simulations",{"native_work_count":3,"search_simulations":3}),
("exact_dp","exact_meta_dp","exact_dp_memoized_states",{"native_work_count":3,"dp_states_expanded":3}),
("dqn","dqn_train_variant","dqn_environment_steps",{"native_work_count":3,"training_env_steps":3})]
def make_contract(method,unit):
 specs=[ComparatorEligibilitySpec(method_id=m,objective_id="regret",evaluation_unit="episode",evaluation_world_manifest_sha256=H("world"),budget_mode="equal_simulation",native_work_unit=u,**IDENTITY) for m,u in ((method,unit),(method+"-control",unit))]
 return build_preregistration_contract(contract_id="record-fixture-"+method,methods=specs)
def make_record(method,unit,counts,**overrides):
 fields=dict(method_id=method,condition_id=IDENTITY["condition_id"],budget_mode="equal_simulation",test_seed_block=IDENTITY["test_seed_block"],test_seed_manifest_sha256=IDENTITY["test_seed_manifest_sha256"],evaluation_world_manifest_sha256=H("world"),hardware_fingerprint="hw-v1",software_fingerprint=IDENTITY["software_fingerprint"],algorithm_seed=IDENTITY["algorithm_seed"],native_work_unit=unit,setup_seconds=0.0,training_seconds=0.0,tuning_seconds=0.0,inference_seconds=0.0,environment_seconds=0.0,scoring_seconds=0.0,validation_seconds=0.0,test_seconds=0.0,end_to_end_wall_seconds=0.0)
 fields.update(counts); fields.update(overrides); return ResourceRecord(**fields).validate()
@pytest.mark.parametrize("family,method,unit,counts",CASES)
def test_completed_record_contract_identity_is_checked_for_every_family(family,method,unit,counts):
 result=audit_contract_record(make_contract(method,unit),make_record(method,unit,counts))
 assert result["contract_method_match"] is True and result["condition_id"]==IDENTITY["condition_id"] and result["algorithm_seed"]==IDENTITY["algorithm_seed"]
@pytest.mark.parametrize("field,value",[("condition_id","wrong-condition"),("test_seed_block","wrong-block"),("test_seed_manifest_sha256",H("wrong-seeds")),("software_fingerprint","wrong-software"),("algorithm_seed",20)])
def test_completed_record_rejects_run_identity_mismatch(field,value):
 _,method,unit,counts=CASES[0]
 with pytest.raises(ValueError,match=field): audit_contract_record(make_contract(method,unit),make_record(method,unit,counts,**{field:value}))
@pytest.mark.parametrize("family,method,unit,counts",CASES)
def test_lifecycle_phase_audit_distinguishes_absent_from_measured_zero(family,method,unit,counts):
 result=audit_lifecycle_phase_measurements(family,make_record(method,unit,counts))
 required=lifecycle_coverage_for(family)["required_phases"]
 assert all(result["phases"][phase]["status"]=="measured_zero" for phase in required)
 undeclared=next(phase for phase in result["phases"] if phase not in required and phase not in lifecycle_coverage_for(family)["optional_phases"])
 assert result["phases"][undeclared]["status"]=="not_declared"

def test_optional_phase_none_is_absent_not_measured_zero():
 _,method,unit,counts=CASES[-1]
 result=audit_lifecycle_phase_measurements("dqn",make_record(method,unit,counts))
 assert result["phases"]["logging"]["status"]=="absent"

@pytest.mark.parametrize("field,value",[("condition_id","different-condition"),("test_seed_block","different-block"),("test_seed_manifest_sha256",H("different-seeds")),("software_fingerprint","different-software")])
def test_pairwise_contract_rejects_matched_run_identity_mismatch(field,value):
    left=ComparatorEligibilitySpec(method_id="left",objective_id="regret",evaluation_unit="episode",
      evaluation_world_manifest_sha256=H("world"),budget_mode="equal_simulation",native_work_unit="unit",**IDENTITY)
    right_identity=dict(IDENTITY); right_identity[field]=value
    right=ComparatorEligibilitySpec(method_id="right",objective_id="regret",evaluation_unit="episode",
      evaluation_world_manifest_sha256=H("world"),budget_mode="equal_simulation",native_work_unit="unit",**right_identity)
    with pytest.raises(ValueError,match="ineligible pair"):
        build_preregistration_contract(contract_id="identity-mismatch",methods=[left,right])
