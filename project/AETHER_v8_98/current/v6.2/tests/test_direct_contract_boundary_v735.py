import hashlib
import pytest
from aether_v6.baseline_instrumentation_v668 import ExecutionContext
from aether_v6.bmps_resource_accounting_v664 import ResourceRecord
from aether_v6.direct_pipeline_validation_v725 import run_validated_direct_adapter
from aether_v6.comparator_eligibility_v714 import ComparatorEligibilitySpec
from aether_v6.evaluation_contract_v719 import build_preregistration_contract

def test_direct_boundary_checks_contract_after_adapter_returns():
 h=lambda x:hashlib.sha256(x.encode()).hexdigest()
 context=ExecutionContext("c","equal_simulation","b",h("s"),h("w"),"hw","sw",3)
 spec=ComparatorEligibilitySpec("m","regret","episode",h("w"),"equal_simulation","unit",condition_id="c",test_seed_block="b",test_seed_manifest_sha256=h("s"),software_fingerprint="sw",algorithm_seed=3)
 other=ComparatorEligibilitySpec("n","regret","episode",h("w"),"equal_simulation","unit",condition_id="c",test_seed_block="b",test_seed_manifest_sha256=h("s"),software_fingerprint="sw",algorithm_seed=4)
 contract=build_preregistration_contract(contract_id="boundary",methods=[spec,other])
 record=ResourceRecord(method_id="m",condition_id="c",budget_mode="equal_simulation",test_seed_block="b",test_seed_manifest_sha256=h("s"),evaluation_world_manifest_sha256=h("w"),hardware_fingerprint="hw",software_fingerprint="sw",algorithm_seed=3,native_work_unit="unit",native_work_count=1,setup_seconds=0.0,inference_seconds=0.0,scoring_seconds=0.0,end_to_end_wall_seconds=0.0)
 adapter=lambda:("ok",record)
 out,got=run_validated_direct_adapter("exact_dp",adapter,execution_context=context,evaluation_contract=contract,evaluation_method_id="m")
 assert out=="ok" and got==record
 bad=ResourceRecord(**{**record.__dict__,"algorithm_seed":9})
 with pytest.raises(ValueError,match="algorithm_seed"):
  run_validated_direct_adapter("exact_dp",lambda:("bad",bad),execution_context=None,evaluation_contract=contract,evaluation_method_id="m")


def test_confirmatory_stage_is_rejected_before_direct_adapter_call():
 h=lambda x:hashlib.sha256(x.encode()).hexdigest()
 specs=[ComparatorEligibilitySpec(x,"regret","episode",h("w"),"equal_simulation","unit") for x in ("m","n")]
 contract=build_preregistration_contract(contract_id="no-confirmatory",methods=specs)
 called=[]
 with pytest.raises(ValueError,match="cannot authorize confirmatory"):
  run_validated_direct_adapter("exact_dp",lambda:called.append(True),evaluation_contract=contract,
    evaluation_method_id="m",execution_stage="confirmatory")
 assert called==[]
