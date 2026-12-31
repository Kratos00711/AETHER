import hashlib
import pytest
from aether_v6.comparator_eligibility_v714 import ComparatorEligibilitySpec
from aether_v6.evaluation_contract_v719 import build_preregistration_contract
from aether_v6.evaluation_preflight_v720 import preflight_development_execution
from aether_v6.isolated_family_runner_v706 import run_isolated_family_adapter

WORLD = hashlib.sha256(b"preflight-world").hexdigest()


def contract():
    methods = [ComparatorEligibilitySpec(
        method_id=name, objective_id="regret", evaluation_unit="episode",
        evaluation_world_manifest_sha256=WORLD, budget_mode="equal_simulation",
        native_work_unit="arm_pulls",
    ) for name in ("method-a", "method-b")]
    return build_preregistration_contract(contract_id="dev-preflight-v1", methods=methods)


def test_development_preflight_is_read_only_and_explicitly_non_confirmatory():
    item = contract()
    before = dict(item)
    result = preflight_development_execution(item, method_id="method-a")
    assert result["status"] == "development_preflight_passed"
    assert result["confirmatory_authorized"] is False
    assert result["seed_allocation_performed"] is False
    assert item == before


def test_preflight_rejects_confirmatory_stage():
    with pytest.raises(ValueError, match="cannot authorize confirmatory"):
        preflight_development_execution(contract(), method_id="method-a", execution_stage="confirmatory")


def test_preflight_rejects_undeclared_method():
    with pytest.raises(ValueError, match="not declared"):
        preflight_development_execution(contract(), method_id="method-c")


def test_family_runner_checks_preflight_before_any_worker_launch():
    with pytest.raises(ValueError, match="cannot authorize confirmatory"):
        run_isolated_family_adapter(
            "not-a-family", context=None, evaluation_contract=contract(),
            evaluation_method_id="method-a", execution_stage="confirmatory",
        )


def test_family_runner_requires_contract_when_preflight_fields_are_used():
    with pytest.raises(ValueError, match="require an evaluation_contract"):
        run_isolated_family_adapter("not-a-family", context=None, evaluation_method_id="method-a")
