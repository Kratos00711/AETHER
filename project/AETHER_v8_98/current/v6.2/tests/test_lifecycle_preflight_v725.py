import hashlib
import pytest
from aether_v6.baseline_instrumentation_v668 import ExecutionContext
from aether_v6.comparator_eligibility_v714 import ComparatorEligibilitySpec
from aether_v6.evaluation_contract_v719 import build_preregistration_contract
from aether_v6.isolated_lifecycle_v700 import run_isolated_lifecycle


def make_contract():
    h=lambda s: hashlib.sha256(s.encode()).hexdigest()
    methods=[ComparatorEligibilitySpec(method_id=m, objective_id="regret", evaluation_unit="episode",
        evaluation_world_manifest_sha256=h("world"), budget_mode="equal_simulation", native_work_unit="calls")
        for m in ("m1","m2")]
    return build_preregistration_contract(contract_id="lifecycle-dev-v725", methods=methods)


def make_context():
    h=lambda s: hashlib.sha256(s.encode()).hexdigest()
    return ExecutionContext("c", "equal_simulation", "test", h("seed"), h("world"), "hw", "sw", 725).validate()


def test_lifecycle_preflight_rejects_confirmatory_before_creating_output(tmp_path):
    out=tmp_path/"must-not-exist"
    with pytest.raises(ValueError, match="cannot authorize confirmatory"):
        run_isolated_lifecycle({"test": ["python", "-c", "print('should not run')"]},
            context=make_context(), output_dir=out, method_id="m1", evaluation_contract=make_contract(),
            evaluation_method_id="m1", execution_stage="confirmatory")
    assert not out.exists()


def test_lifecycle_preflight_requires_contract_for_nondefault_stage(tmp_path):
    with pytest.raises(ValueError, match="require an evaluation_contract"):
        run_isolated_lifecycle({"test": ["python", "-c", "pass"]}, context=make_context(),
            output_dir=tmp_path/"no", method_id="m1", execution_stage="confirmatory")
