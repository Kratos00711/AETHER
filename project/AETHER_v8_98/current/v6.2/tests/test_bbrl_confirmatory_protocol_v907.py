import json
import pytest
from aether_v6.bbrl_confirmatory_protocol_v907 import (
    OperationalLimits, build_protocol, validate_protocol, inspect_matrix_for_protocol,
    classify_failure, remaining_budget_seconds, write_json_atomic,
)

@pytest.fixture
def protocol():
    return build_protocol()

@pytest.fixture
def plan():
    return {"plan_sha256": "a" * 64, "conditions": [
        {"condition_id": "beb-a", "algorithm": "BEBAgent", "prior": "accurate"},
        {"condition_id": "beb-i", "algorithm": "BEBAgent", "prior": "inaccurate"},
        {"condition_id": "bfs-a", "algorithm": "BFS3Agent", "prior": "accurate"},
        {"condition_id": "bfs-i", "algorithm": "BFS3Agent", "prior": "inaccurate"},
    ]}

def test_protocol_schema_and_target(protocol):
    assert protocol["schema"].endswith("v907") and protocol["benchmark_target"]["mdp_count"] == 500

def test_protocol_hash_validates(protocol):
    validate_protocol(protocol)

def test_protocol_tampering_rejected(protocol):
    protocol["limits"]["threads_per_condition"] = 8
    with pytest.raises(ValueError, match="hash mismatch"):
        validate_protocol(protocol)

def test_all_operational_limits_are_positive():
    OperationalLimits().validate()

def test_zero_condition_timeout_rejected():
    with pytest.raises(ValueError, match="positive integer"):
        OperationalLimits(per_condition_wall_seconds=0).validate()

def test_per_condition_cannot_exceed_batch():
    with pytest.raises(ValueError, match="cannot exceed"):
        OperationalLimits(per_condition_wall_seconds=4000).validate()

def test_parallel_execution_rejected():
    with pytest.raises(ValueError, match="serial"):
        OperationalLimits(max_parallel_conditions=2).validate()

def test_matrix_blocked_when_500_scope_unresolved(protocol, plan):
    report = inspect_matrix_for_protocol(protocol, plan, observed_mdp_count=30, artifact_bindings_admitted=True)
    assert not report["admitted"] and "500_mdp_allocation_scope_unresolved" in report["blocking_reasons"]

def test_matrix_blocked_when_mdp_count_is_30(protocol, plan):
    report = inspect_matrix_for_protocol(protocol, plan, observed_mdp_count=30, artifact_bindings_admitted=True)
    assert "observed_mdp_count_does_not_match_500_target" in report["blocking_reasons"]

def test_matrix_blocked_when_artifacts_not_admitted(protocol, plan):
    report = inspect_matrix_for_protocol(protocol, plan, observed_mdp_count=500, artifact_bindings_admitted=False)
    assert "artifact_bindings_not_admitted" in report["blocking_reasons"]

def test_matrix_requires_both_algorithms(protocol, plan):
    plan["conditions"] = plan["conditions"][:2]
    report = inspect_matrix_for_protocol(protocol, plan, observed_mdp_count=500, artifact_bindings_admitted=True)
    assert "required_algorithm_missing" in report["blocking_reasons"]

def test_matrix_requires_prior_pair(protocol, plan):
    plan["conditions"] = plan["conditions"][:1] + plan["conditions"][2:]
    report = inspect_matrix_for_protocol(protocol, plan, observed_mdp_count=500, artifact_bindings_admitted=True)
    assert any("prior_pair_incomplete" in x for x in report["blocking_reasons"])

def test_timeout_not_automatically_retried():
    assert classify_failure(exit_code=0, timed_out=True, parser_admitted=False, artifact_complete=False) == "TIMED_OUT_NO_AUTOMATIC_RETRY"

def test_nonzero_exit_is_infrastructure_retry_eligible():
    assert classify_failure(exit_code=2, timed_out=False, parser_admitted=False, artifact_complete=False).startswith("INFRASTRUCTURE_FAILURE")

def test_parser_failure_is_not_retried():
    assert classify_failure(exit_code=0, timed_out=False, parser_admitted=False, artifact_complete=True) == "SCIENTIFIC_OR_PARSER_FAILURE_NO_RETRY"

def test_success_requires_parser_and_artifact():
    assert classify_failure(exit_code=0, timed_out=False, parser_admitted=True, artifact_complete=True) == "SUCCEEDED"

def test_remaining_budget_recalculates():
    assert remaining_budget_seconds(batch_started_monotonic=10.0, now_monotonic=25.0, total_limit_seconds=100, condition_limit_seconds=30) == 30
    assert remaining_budget_seconds(batch_started_monotonic=10.0, now_monotonic=95.0, total_limit_seconds=100, condition_limit_seconds=30) == 15

def test_remaining_budget_never_negative():
    assert remaining_budget_seconds(batch_started_monotonic=0, now_monotonic=200, total_limit_seconds=100, condition_limit_seconds=30) == 0

def test_atomic_protocol_write(tmp_path, protocol):
    p = tmp_path / "protocol.json"
    digest = write_json_atomic(p, protocol)
    assert p.exists() and digest and json.loads(p.read_text())["protocol_sha256"] == protocol["protocol_sha256"]
