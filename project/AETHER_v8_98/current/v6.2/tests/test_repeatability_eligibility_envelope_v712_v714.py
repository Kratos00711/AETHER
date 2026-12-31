import hashlib
import multiprocessing
import pytest

from aether_v6.baseline_instrumentation_v668 import ExecutionContext
from aether_v6.bmps_resource_accounting_v664 import ResourceRecord
from aether_v6.isolated_family_runner_v706 import (
    _make_worker_result_envelope, _decode_worker_result_envelope,
    run_isolated_family_adapter,
)
from aether_v6.comparator_eligibility_v714 import (
    ComparatorEligibilitySpec, assess_pairwise_eligibility,
)


def make_context(seed=41):
    h = lambda value: hashlib.sha256(value.encode()).hexdigest()
    return ExecutionContext("repeatability-toy", "equal_simulation", "repeatability-block",
        h("heldout-seeds"), h("toy-world"), "test-hardware", "test-software", seed).validate()


def toy_record():
    return ResourceRecord(
        method_id="bandit_greedy", condition_id="toy", budget_mode="equal_simulation",
        test_seed_block="repeatability-block", hardware_fingerprint="test-hardware",
        software_fingerprint="test-software", test_seed_manifest_sha256=hashlib.sha256(b"heldout-seeds").hexdigest(),
        evaluation_world_manifest_sha256=hashlib.sha256(b"toy-world").hexdigest(),
        inference_actions=3, native_work_unit="greedy_posterior_mean_arm_evaluations",
        native_work_count=3, algorithm_seed=41,
    ).validate()


def test_worker_result_envelope_round_trip_and_checksum_rejection():
    record = toy_record()
    envelope = _make_worker_result_envelope({"action": 1, "score": 0.5}, record)
    output, record_data = _decode_worker_result_envelope(envelope)
    assert output == {"action": 1, "score": 0.5}
    assert record_data == record.as_dict()

    corrupt_output = dict(envelope)
    corrupt_output["output_blob"] = envelope["output_blob"] + b"x"
    with pytest.raises(ValueError, match="output checksum"):
        _decode_worker_result_envelope(corrupt_output)

    corrupt_record = dict(envelope)
    corrupt_record["record"] = {**envelope["record"], "native_work_count": 999}
    with pytest.raises(ValueError, match="record checksum"):
        _decode_worker_result_envelope(corrupt_record)


def test_worker_result_envelope_rejects_unknown_schema():
    with pytest.raises(ValueError, match="unsupported"):
        _decode_worker_result_envelope({"schema": "future.v99"})


@pytest.mark.skipif("spawn" not in multiprocessing.get_all_start_methods(), reason="spawn unavailable")
def test_bandit_repeated_spawn_runs_are_deterministic():
    from aether_v6.bandit_pipeline_v681_v682 import make_bandit_execution_context
    context = make_bandit_execution_context(seed=41, arms=3, horizon=5, prior=(2.0, 2.0))
    first_output, first_record = run_isolated_family_adapter(
        "bandit", 41, "greedy", arms=3, horizon=5, context=context, timeout_seconds=45)
    second_output, second_record = run_isolated_family_adapter(
        "bandit", 41, "greedy", arms=3, horizon=5, context=context, timeout_seconds=45)
    assert first_output == second_output
    assert first_record.native_work_unit == second_record.native_work_unit
    assert first_record.native_work_count == second_record.native_work_count
    assert first_record.inference_actions == second_record.inference_actions


@pytest.mark.skipif("spawn" not in multiprocessing.get_all_start_methods(), reason="spawn unavailable")
def test_exact_dp_repeated_spawn_runs_are_deterministic():
    context = ExecutionContext(
        "repeatability-exact-dp", "equal_simulation", "solver-call",
        hashlib.sha256(b"solver-seeds").hexdigest(), hashlib.sha256(b"solver-world").hexdigest(),
        "test-hardware", "test-software", 23,
    ).validate()
    kwargs = dict(context=context, alpha=[2, 3], beta=[3, 2], cost=0.1,
                  horizon=3, max_states=10000, timeout_seconds=45)
    first_output, first_record = run_isolated_family_adapter("exact_dp", **kwargs)
    second_output, second_record = run_isolated_family_adapter("exact_dp", **kwargs)
    assert first_output == second_output
    assert first_record.native_work_unit == second_record.native_work_unit
    assert first_record.native_work_count == second_record.native_work_count


def _spec(method, unit, *, objective="terminal_regret", eval_unit="heldout_episode",
          world=None, budget="equal_simulation", cost_model=None, hw=None, clock=None):
    return ComparatorEligibilitySpec(
        method_id=method, objective_id=objective, evaluation_unit=eval_unit,
        evaluation_world_manifest_sha256=world or hashlib.sha256(b"world").hexdigest(),
        budget_mode=budget, native_work_unit=unit, cost_model_id=cost_model,
        hardware_fingerprint=hw, wallclock_measurement_method=clock,
    )


def test_eligibility_rejects_different_native_units_without_cost_model():
    left = _spec("method_a", "posterior_draws")
    right = _spec("method_b", "dp_states")
    result = assess_pairwise_eligibility(left, right)
    assert not result.eligible
    assert "HETEROGENEOUS_NATIVE_UNITS_WITHOUT_SHARED_COST_MODEL" in result.reason_codes


def test_eligibility_accepts_explicit_shared_cost_model_for_simulation_budget():
    left = _spec("method_a", "posterior_draws", cost_model="cost-v1")
    right = _spec("method_b", "dp_states", cost_model="cost-v1")
    assert assess_pairwise_eligibility(left, right).eligible


def test_eligibility_rejects_objective_world_and_evaluation_unit_mismatch():
    left = _spec("method_a", "same")
    right = _spec("method_b", "same", objective="other", eval_unit="solver_call",
                  world=hashlib.sha256(b"other-world").hexdigest())
    result = assess_pairwise_eligibility(left, right)
    assert not result.eligible
    assert set(result.reason_codes) == {
        "OBJECTIVE_MISMATCH", "EVALUATION_UNIT_MISMATCH", "WORLD_MANIFEST_MISMATCH"
    }


def test_equal_wallclock_requires_matching_hardware_and_measurement_scope():
    left = _spec("method_a", "posterior_draws", budget="equal_wallclock",
                 hw="machine-a", clock="monotonic_wall_v1")
    right = _spec("method_b", "dp_states", budget="equal_wallclock",
                  hw="machine-b", clock="process_wall_v1")
    result = assess_pairwise_eligibility(left, right)
    assert not result.eligible
    assert "HARDWARE_MISMATCH" in result.reason_codes
    assert "WALLCLOCK_MEASUREMENT_MISMATCH" in result.reason_codes


def test_eligibility_rejects_malformed_world_digest():
    bad = _spec("method_a", "native")
    bad = ComparatorEligibilitySpec(**{**bad.__dict__, "evaluation_world_manifest_sha256": "not-a-digest"})
    with pytest.raises(ValueError, match="SHA-256"):
        bad.validate()



def test_lifecycle_coverage_declares_all_registered_families_and_scope():
    from aether_v6.isolated_family_runner_v706 import FAMILY_ADAPTERS
    from aether_v6.comparator_eligibility_v714 import LIFECYCLE_COVERAGE, lifecycle_coverage_for
    assert set(LIFECYCLE_COVERAGE) == set(FAMILY_ADAPTERS)
    assert lifecycle_coverage_for("bamcp")["scope"] == "search_call"
    assert lifecycle_coverage_for("exact_dp")["required_phases"] == ("inference",)
    assert lifecycle_coverage_for("dqn")["optional_phases"] == ("setup", "logging")
    with pytest.raises(ValueError, match="unknown"):
        lifecycle_coverage_for("not-a-family")


def test_worker_envelope_rejects_oversized_output_before_deserialization(monkeypatch):
    import aether_v6.isolated_family_runner_v706 as runner
    envelope = runner._make_worker_result_envelope({"action": 1}, toy_record())
    monkeypatch.setattr(runner, "MAX_WORKER_OUTPUT_BYTES", 1)
    with pytest.raises(ValueError, match="output payload exceeds"):
        runner._decode_worker_result_envelope(envelope)


def test_worker_envelope_rejects_oversized_record_before_acceptance(monkeypatch):
    import aether_v6.isolated_family_runner_v706 as runner
    envelope = runner._make_worker_result_envelope({"action": 1}, toy_record())
    monkeypatch.setattr(runner, "MAX_WORKER_RECORD_BYTES", 1)
    with pytest.raises(ValueError, match="record payload exceeds"):
        runner._decode_worker_result_envelope(envelope)


def test_worker_envelope_refuses_to_create_oversized_output(monkeypatch):
    import aether_v6.isolated_family_runner_v706 as runner
    monkeypatch.setattr(runner, "MAX_WORKER_OUTPUT_BYTES", 1)
    with pytest.raises(ValueError, match="output payload exceeds"):
        runner._make_worker_result_envelope({"action": 1}, toy_record())
