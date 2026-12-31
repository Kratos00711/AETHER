"""Cross-family fail-closed contract preflight regression (v7.30)."""
import hashlib
import pytest

from aether_v6.comparator_eligibility_v714 import ComparatorEligibilitySpec
from aether_v6.evaluation_contract_v719 import build_preregistration_contract, verify_preregistration_contract
from aether_v6.isolated_family_runner_v706 import run_isolated_family_adapter
from aether_v6.baseline_instrumentation_v668 import ExecutionContext


def _h(text):
    return hashlib.sha256(text.encode()).hexdigest()


def _contract():
    specs = [
        ComparatorEligibilitySpec(
            method_id=method, objective_id="decision_regret", evaluation_unit="episode",
            evaluation_world_manifest_sha256=_h("world"), budget_mode="equal_simulation",
            native_work_unit="unit", cost_model_id=None,
        )
        for method in ("method-a", "method-b")
    ]
    return build_preregistration_contract(contract_id="v730-development-only", methods=specs)


def _context():
    return ExecutionContext(
        condition_id="preflight-only", budget_mode="equal_simulation",
        test_seed_block="none", test_seed_manifest_sha256=_h("seeds"),
        evaluation_world_manifest_sha256=_h("world"), hardware_fingerprint="hw",
        software_fingerprint="sw", algorithm_seed=1,
    ).validate()


@pytest.mark.parametrize("family", ["bandit", "voc", "bmps", "bamcp", "uct", "exact_dp", "dqn"])
def test_unfrozen_contract_cannot_launch_confirmatory_execution_for_any_family(family):
    # Deliberately omit family-specific arguments: preflight must reject before
    # worker creation or adapter argument validation can be reached.
    with pytest.raises(ValueError, match="cannot authorize confirmatory execution"):
        run_isolated_family_adapter(
            family, context=_context(), evaluation_contract=_contract(),
            evaluation_method_id="method-a", execution_stage="confirmatory",
        )


def test_contract_checksum_detects_any_post_build_edit():
    contract = _contract()
    assert verify_preregistration_contract(contract)
    contract["methods"][0]["native_work_unit"] = "tampered-unit"
    with pytest.raises(ValueError, match="checksum mismatch"):
        verify_preregistration_contract(contract)
