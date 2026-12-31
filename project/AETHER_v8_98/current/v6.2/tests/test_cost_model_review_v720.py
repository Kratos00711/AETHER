import hashlib
import pytest
from aether_v6.cost_model_review_v720 import (
    build_cost_model_review, verify_cost_model_review, cost_model_evidence_map,
)

EVIDENCE = hashlib.sha256(b"reviewed cost model source artifact").hexdigest()


def build(decision="approved"):
    return build_cost_model_review(
        cost_model_id="native-work-v1", evidence_sha256=EVIDENCE,
        reviewer_id="independent-reviewer-01", decision=decision,
        assumptions=["linear conversion within measured range"],
        units={"posterior_draws": "number of posterior draws", "dp_states": "expanded DP states"},
        sensitivity={"base": 1.0, "low_conversion": 0.8, "high_conversion": 1.2},
        applicability=["CPU development benchmark", "equal_simulation budget"],
        reviewed_at="2026-12-04T12:00:00+05:30",
    )


def test_approved_review_is_integrity_checked_and_returns_evidence_digest():
    review = build()
    assert verify_cost_model_review(review) == EVIDENCE


def test_unapproved_review_fails_closed():
    with pytest.raises(ValueError, match="explicit approval"):
        verify_cost_model_review(build("needs_revision"))


def test_review_detects_mutation():
    review = build()
    review["units"]["dp_states"] = "edited"
    with pytest.raises(ValueError, match="checksum mismatch"):
        verify_cost_model_review(review)


@pytest.mark.parametrize("kwargs", [
    {"assumptions": []}, {"units": {"only": "one"}},
    {"sensitivity": {}}, {"applicability": []},
])
def test_review_requires_complete_audit_fields(kwargs):
    values = dict(
        cost_model_id="m", evidence_sha256=EVIDENCE, reviewer_id="r", decision="approved",
        assumptions=["a"], units={"x": "x unit", "y": "y unit"},
        sensitivity={"base": 1}, applicability=["scope"], reviewed_at="2026-12-04",
    )
    values.update(kwargs)
    with pytest.raises(ValueError):
        build_cost_model_review(**values)


def test_approved_review_exports_contract_evidence_and_rejected_review_does_not():
    assert cost_model_evidence_map([build()]) == {"native-work-v1": EVIDENCE}
    with pytest.raises(ValueError, match="explicit approval"):
        cost_model_evidence_map([build("rejected")])


def test_duplicate_cost_model_reviews_are_rejected():
    with pytest.raises(ValueError, match="duplicate"):
        cost_model_evidence_map([build(), build()])


def test_approved_review_digest_flows_into_preregistration_contract():
    from aether_v6.comparator_eligibility_v714 import ComparatorEligibilitySpec
    from aether_v6.evaluation_contract_v719 import build_preregistration_contract
    world = hashlib.sha256(b"cost-review-contract-world").hexdigest()
    methods = [
        ComparatorEligibilitySpec(
            method_id="draw-method", objective_id="regret", evaluation_unit="episode",
            evaluation_world_manifest_sha256=world, budget_mode="equal_simulation",
            native_work_unit="posterior_draws", cost_model_id="native-work-v1",
        ),
        ComparatorEligibilitySpec(
            method_id="dp-method", objective_id="regret", evaluation_unit="episode",
            evaluation_world_manifest_sha256=world, budget_mode="equal_simulation",
            native_work_unit="dp_states", cost_model_id="native-work-v1",
        ),
    ]
    evidence = cost_model_evidence_map([build()])
    contract = build_preregistration_contract(
        contract_id="reviewed-cost-model-contract", methods=methods,
        cost_model_evidence=evidence,
    )
    assert contract["cost_model_evidence_sha256"] == {"native-work-v1": EVIDENCE}
