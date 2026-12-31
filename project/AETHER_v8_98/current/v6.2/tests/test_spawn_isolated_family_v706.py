import hashlib
import os
import pytest

from aether_v6.baseline_instrumentation_v668 import ExecutionContext
from aether_v6.bandit_pipeline_v681_v682 import (
    make_bandit_execution_context, run_bandit_comparator_episode,
)
from aether_v6.isolated_family_runner_v706 import (
    FAMILY_ADAPTERS, run_isolated_family_adapter, run_spawn_isolated_adapter,
)


def test_family_registry_covers_all_integrated_comparator_families():
    assert set(FAMILY_ADAPTERS) == {"bandit", "voc", "bmps", "bamcp", "uct", "exact_dp", "dqn"}


@pytest.mark.skipif("spawn" not in __import__("multiprocessing").get_all_start_methods(),
                    reason="multiprocessing spawn unavailable")
def test_bandit_spawn_isolation_preserves_policy_output_and_native_work():
    context = make_bandit_execution_context(seed=41, arms=3, horizon=5, prior=(2.0, 2.0))
    direct_output, direct_pipeline = run_bandit_comparator_episode(
        41, "greedy", arms=3, horizon=5, context=context)
    isolated_output, isolated_record = run_isolated_family_adapter(
        "bandit", 41, "greedy", arms=3, horizon=5, context=context, timeout_seconds=30)
    assert isolated_output == direct_output
    assert isolated_record.native_work_unit == direct_pipeline.record.native_work_unit
    assert isolated_record.native_work_count == direct_pipeline.record.native_work_count
    assert isolated_record.inference_actions == direct_pipeline.record.inference_actions
    assert "spawn-isolated adapter" in isolated_record.notes


def test_spawn_runner_rejects_invalid_timeout_before_starting_worker():
    context = make_bandit_execution_context(seed=3, arms=2, horizon=2, prior=(2.0, 2.0))
    with pytest.raises(ValueError, match="timeout_seconds"):
        run_spawn_isolated_adapter("aether_v6.bandit_pipeline_v681_v682",
            "run_bandit_comparator_episode", (3, "greedy"),
            {"arms": 2, "horizon": 2, "context": context},
            context=context, timeout_seconds=float("nan"))


def test_spawn_runner_rejects_nested_local_worker_target():
    from aether_v6.isolated_family_runner_v706 import _resolve
    with pytest.raises(ValueError, match="module scope"):
        _resolve("aether_v6.isolated_family_runner_v706", "outer.<locals>.inner")

@pytest.mark.skipif("spawn" not in __import__("multiprocessing").get_all_start_methods(),
                    reason="multiprocessing spawn unavailable")
def test_exact_dp_spawn_isolation_preserves_decision_and_state_count():
    context = ExecutionContext(
        condition_id="spawn_exact_dp_toy", budget_mode="equal_simulation",
        test_seed_block="not_an_episode_solver_call",
        test_seed_manifest_sha256=hashlib.sha256(b"exact-dp-seed").hexdigest(),
        evaluation_world_manifest_sha256=hashlib.sha256(b"exact-dp-world").hexdigest(),
        hardware_fingerprint="test-hw", software_fingerprint="test-sw", algorithm_seed=9,
    ).validate()
    from aether_v6.advanced_baseline_pipeline_v692_v693 import run_exact_dp_decision_pipeline
    direct_output, direct_pipeline = run_exact_dp_decision_pipeline(
        context=context, alpha=[2, 3], beta=[3, 2], cost=0.1, horizon=2, max_states=10000)
    isolated_output, isolated_record = run_isolated_family_adapter(
        "exact_dp", context=context, alpha=[2, 3], beta=[3, 2],
        cost=0.1, horizon=2, max_states=10000, timeout_seconds=30)
    assert isolated_output == direct_output
    assert isolated_record.native_work_unit == direct_pipeline.record.native_work_unit
    assert isolated_record.native_work_count == direct_pipeline.record.native_work_count
    assert isolated_record.dp_states_expanded == direct_pipeline.record.dp_states_expanded



@pytest.mark.skipif("spawn" not in __import__("multiprocessing").get_all_start_methods(),
                    reason="multiprocessing spawn unavailable")
def test_family_dispatcher_audits_completed_record_against_contract():
    from aether_v6.comparator_eligibility_v714 import ComparatorEligibilitySpec
    from aether_v6.evaluation_contract_v719 import build_preregistration_contract

    context = make_bandit_execution_context(seed=51, arms=3, horizon=3, prior=(2.0, 2.0))
    unit = "greedy_posterior_mean_arm_evaluations"
    specs = [
        ComparatorEligibilitySpec(
            method_id=method, objective_id="regret", evaluation_unit="episode",
            evaluation_world_manifest_sha256=context.evaluation_world_manifest_sha256,
            budget_mode=context.budget_mode, native_work_unit=unit,
        )
        for method in ("bandit_greedy", "control")
    ]
    contract = build_preregistration_contract(
        contract_id="spawn-family-contract", methods=specs
    )
    output, record = run_isolated_family_adapter(
        "bandit", 51, "greedy", arms=3, horizon=3, context=context,
        evaluation_contract=contract, evaluation_method_id="bandit_greedy",
        timeout_seconds=30,
    )
    assert output["method"] == "greedy"
    assert record.method_id == "bandit_greedy"


@pytest.mark.skipif("spawn" not in __import__("multiprocessing").get_all_start_methods(),
                    reason="multiprocessing spawn unavailable")
def test_family_dispatcher_rejects_contract_native_unit_drift_after_worker():
    from aether_v6.comparator_eligibility_v714 import ComparatorEligibilitySpec
    from aether_v6.evaluation_contract_v719 import build_preregistration_contract

    context = make_bandit_execution_context(seed=52, arms=3, horizon=3, prior=(2.0, 2.0))
    specs = [
        ComparatorEligibilitySpec(
            method_id=method, objective_id="regret", evaluation_unit="episode",
            evaluation_world_manifest_sha256=context.evaluation_world_manifest_sha256,
            budget_mode=context.budget_mode, native_work_unit="incorrect_native_unit",
        )
        for method in ("bandit_greedy", "control")
    ]
    contract = build_preregistration_contract(
        contract_id="spawn-family-contract-bad", methods=specs
    )
    with pytest.raises(ValueError, match="native_work_unit does not match contract"):
        run_isolated_family_adapter(
            "bandit", 52, "greedy", arms=3, horizon=3, context=context,
            evaluation_contract=contract, evaluation_method_id="bandit_greedy",
            timeout_seconds=30,
        )
