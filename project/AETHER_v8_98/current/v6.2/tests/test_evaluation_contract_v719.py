import hashlib
import pytest

from aether_v6.comparator_eligibility_v714 import ComparatorEligibilitySpec
from aether_v6.evaluation_contract_v719 import (
    build_preregistration_contract, verify_preregistration_contract,
)

WORLD = hashlib.sha256(b"heldout-worlds-v1").hexdigest()
COST_EVIDENCE = hashlib.sha256(b"independent-cost-model-review-artifact").hexdigest()


def spec(method, unit, *, cost_model=None, objective="terminal_regret",
         eval_unit="heldout_episode", world=WORLD, budget="equal_simulation"):
    return ComparatorEligibilitySpec(
        method_id=method, objective_id=objective, evaluation_unit=eval_unit,
        evaluation_world_manifest_sha256=world, budget_mode=budget,
        native_work_unit=unit, cost_model_id=cost_model,
    )


def test_contract_is_deterministic_and_explicitly_unfrozen():
    methods = [spec("greedy", "arm_pulls"), spec("thompson", "arm_pulls")]
    a = build_preregistration_contract(contract_id="bandit-primary-v1", methods=methods)
    b = build_preregistration_contract(contract_id="bandit-primary-v1", methods=methods)
    assert a == b
    assert a["status"] == "draft_not_frozen"
    assert a["pairwise_eligibility"][0]["eligibility_basis"] == "same_native_work_unit"
    assert verify_preregistration_contract(a)


def test_contract_rejects_heterogeneous_units_without_cost_model():
    methods = [spec("voc", "leaf_computations"), spec("exact_dp", "dp_states")]
    with pytest.raises(ValueError, match="HETEROGENEOUS_NATIVE_UNITS"):
        build_preregistration_contract(contract_id="bad-units", methods=methods)


def test_contract_requires_evidence_digest_for_shared_cost_model():
    methods = [
        spec("method_a", "posterior_draws", cost_model="model-v1"),
        spec("method_b", "dp_states", cost_model="model-v1"),
    ]
    with pytest.raises(ValueError, match="evidence SHA-256"):
        build_preregistration_contract(contract_id="missing-cost-evidence", methods=methods)


def test_contract_accepts_documented_shared_cost_model_but_does_not_claim_validation():
    methods = [
        spec("method_a", "posterior_draws", cost_model="model-v1"),
        spec("method_b", "dp_states", cost_model="model-v1"),
    ]
    contract = build_preregistration_contract(
        contract_id="documented-cost-model", methods=methods,
        cost_model_evidence={"model-v1": COST_EVIDENCE},
    )
    assert contract["pairwise_eligibility"][0]["eligibility_basis"] == "shared_cost_model_evidence_digest"
    assert contract["cost_model_evidence_sha256"] == {"model-v1": COST_EVIDENCE}
    assert any("not scientific validity" in item for item in contract["limitations"])


@pytest.mark.parametrize("field, value", [
    ("objective_id", "different-objective"),
    ("evaluation_unit", "solver_call"),
    ("evaluation_world_manifest_sha256", hashlib.sha256(b"different-worlds").hexdigest()),
    ("budget_mode", "joint_cap"),
])
def test_contract_rejects_comparison_parity_mismatch(field, value):
    left = spec("left", "same-unit")
    kwargs = dict(
        objective=left.objective_id, eval_unit=left.evaluation_unit,
        world=left.evaluation_world_manifest_sha256, budget=left.budget_mode,
    )
    if field == "objective_id":
        kwargs["objective"] = value
    elif field == "evaluation_unit":
        kwargs["eval_unit"] = value
    elif field == "evaluation_world_manifest_sha256":
        kwargs["world"] = value
    elif field == "budget_mode":
        kwargs["budget"] = value
    right = spec("right", "same-unit", **kwargs)
    with pytest.raises(ValueError, match="ineligible pair"):
        build_preregistration_contract(contract_id="mismatch", methods=[left, right])


def test_contract_digest_detects_post_creation_mutation():
    contract = build_preregistration_contract(
        contract_id="digest-check", methods=[spec("a", "same"), spec("b", "same")]
    )
    contract["methods"][0]["native_work_unit"] = "edited-after-build"
    with pytest.raises(ValueError, match="checksum mismatch"):
        verify_preregistration_contract(contract)


def test_contract_rejects_duplicate_method_ids_and_bad_evidence_hash():
    with pytest.raises(ValueError, match="unique"):
        build_preregistration_contract(
            contract_id="duplicate", methods=[spec("same", "unit"), spec("same", "unit")]
        )
    methods = [
        spec("method_a", "posterior_draws", cost_model="model-v1"),
        spec("method_b", "dp_states", cost_model="model-v1"),
    ]
    with pytest.raises(ValueError, match="lowercase SHA-256"):
        build_preregistration_contract(
            contract_id="bad-digest", methods=methods,
            cost_model_evidence={"model-v1": "not-a-digest"},
        )
