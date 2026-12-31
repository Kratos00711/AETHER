import pytest

from aether_v6.baseline_instrumentation_v668 import ExecutionContext
from aether_v6.comparator_pipeline_v680 import (
    PhaseCall, PhaseMeasurement, PipelinePlan, run_comparator_pipeline,
)


@pytest.fixture
def context():
    return ExecutionContext(
        condition_id="condition-a", budget_mode="equal_wallclock",
        test_seed_block="dev-test-v1", test_seed_manifest_sha256="a" * 64,
        evaluation_world_manifest_sha256="b" * 64,
        hardware_fingerprint="cpu-test", software_fingerprint="env-test",
        algorithm_seed=17,
    )


def test_callback_runner_extracts_counters_from_returned_values(context):
    outputs, assembled = run_comparator_pipeline(
        method_id="finite_horizon_uct", context=context,
        phases=(
            PhaseCall("setup", lambda: {"ready": True}),
            PhaseCall(
                "inference", lambda: {"simulations": 120, "nodes": 44},
                lambda out: PhaseMeasurement(
                    counts={"search_simulations": out["simulations"],
                            "search_nodes_expanded": out["nodes"]},
                    native_work_unit="finite_horizon_uct_simulations",
                    native_work_count=out["simulations"],
                ),
            ),
            PhaseCall("test", lambda: {"episodes": 8},
                      lambda out: PhaseMeasurement(test_episodes=out["episodes"])),
        ),
        plan=PipelinePlan(
            required_phases=("setup", "inference", "test"),
            single_phase_count_fields=("test_episodes", "native_work_count",
                                       "search_simulations", "search_nodes_expanded"),
        ),
    )
    record = assembled.record
    assert outputs[1] == {"simulations": 120, "nodes": 44}
    assert record.search_simulations == 120
    assert record.search_nodes_expanded == 44
    assert record.native_work_unit == "finite_horizon_uct_simulations"
    assert record.native_work_count == 120
    assert record.test_episodes == 8
    assert record.setup_seconds is not None
    assert record.inference_seconds is not None
    assert record.test_seconds is not None
    assert record.end_to_end_wall_seconds >= (
        record.setup_seconds + record.inference_seconds + record.test_seconds
    )


def test_plan_missing_phase_fails_closed(context):
    with pytest.raises(ValueError, match="missing required phases"):
        run_comparator_pipeline(
            method_id="toy", context=context,
            phases=(PhaseCall("setup", lambda: None),),
            plan=PipelinePlan(required_phases=("setup", "inference", "test"),
                             required_resource_fields=()),
        )


def test_exception_does_not_return_partial_success_record(context):
    def fail():
        raise RuntimeError("phase failed")

    with pytest.raises(RuntimeError, match="phase failed"):
        run_comparator_pipeline(
            method_id="toy", context=context,
            phases=(PhaseCall("setup", lambda: None), PhaseCall("test", fail)),
            plan=PipelinePlan(required_phases=("setup", "test"), required_resource_fields=()),
        )


def test_post_call_extractor_failure_blocks_assembly(context):
    with pytest.raises(ValueError, match="measure callback must return PhaseMeasurement"):
        run_comparator_pipeline(
            method_id="toy", context=context,
            phases=(PhaseCall("test", lambda: 5, lambda _out: {"test_episodes": 5}),),
            plan=PipelinePlan(required_phases=("test",), required_resource_fields=()),
        )


def test_unknown_or_invalid_counter_rejected(context):
    with pytest.raises(ValueError, match="invalid phase count fields"):
        run_comparator_pipeline(
            method_id="toy", context=context,
            phases=(PhaseCall("test", lambda: None,
                              lambda _out: PhaseMeasurement(counts={"invented_counter": 3})),),
            plan=PipelinePlan(required_phases=("test",), required_resource_fields=()),
        )


def test_repeated_counts_require_explicit_additive_policy(context):
    phases = (
        PhaseCall("training", lambda: 2,
                  lambda out: PhaseMeasurement(counts={"training_env_steps": out})),
        PhaseCall("validation", lambda: 3,
                  lambda out: PhaseMeasurement(counts={"training_env_steps": out})),
        PhaseCall("test", lambda: 1, lambda _out: PhaseMeasurement(test_episodes=1)),
    )
    with pytest.raises(ValueError, match="require an explicit additive policy"):
        run_comparator_pipeline(
            method_id="toy", context=context, phases=phases,
            plan=PipelinePlan(required_phases=("training", "validation", "test"),
                              required_resource_fields=("test_episodes",)),
        )


def test_repeated_counts_sum_only_when_explicitly_additive(context):
    phases = (
        PhaseCall("training", lambda: 2,
                  lambda out: PhaseMeasurement(counts={"training_env_steps": out})),
        PhaseCall("validation", lambda: 3,
                  lambda out: PhaseMeasurement(counts={"training_env_steps": out})),
        PhaseCall("test", lambda: {"steps": 0, "episodes": 1},
                  lambda out: PhaseMeasurement(counts={"training_env_steps": out["steps"]},
                                               test_episodes=out["episodes"])),
    )
    _, assembled = run_comparator_pipeline(
        method_id="toy", context=context, phases=phases,
        plan=PipelinePlan(required_phases=("training", "validation", "test"),
                          additive_count_fields=("training_env_steps",),
                          required_resource_fields=("test_episodes",)),
    )
    assert assembled.record.training_env_steps == 5


def test_native_unit_mismatch_across_phases_rejected(context):
    phases = (
        PhaseCall("inference", lambda: 10,
                  lambda out: PhaseMeasurement(native_work_unit="unit-a", native_work_count=out)),
        PhaseCall("test", lambda: 12,
                  lambda out: PhaseMeasurement(native_work_unit="unit-b", native_work_count=out,
                                               test_episodes=2)),
    )
    with pytest.raises(ValueError, match="native_work_unit"):
        run_comparator_pipeline(
            method_id="toy", context=context, phases=phases,
            plan=PipelinePlan(required_phases=("inference", "test"),
                              additive_count_fields=("native_work_count",),
                              required_resource_fields=("test_episodes",)),
        )


def test_test_episode_counter_must_be_attached_to_one_phase(context):
    phases = (
        PhaseCall("validation", lambda: None,
                  lambda _out: PhaseMeasurement(test_episodes=5)),
        PhaseCall("test", lambda: None,
                  lambda _out: PhaseMeasurement(test_episodes=5)),
    )
    with pytest.raises(ValueError, match="single-phase count test_episodes"):
        run_comparator_pipeline(
            method_id="toy", context=context, phases=phases,
            plan=PipelinePlan(required_phases=("validation", "test"),
                              required_resource_fields=()),
        )


def test_only_real_phase_time_is_populated_and_memory_stays_unknown(context):
    _, assembled = run_comparator_pipeline(
        method_id="toy", context=context,
        phases=(PhaseCall("test", lambda: "ok",
                          lambda _out: PhaseMeasurement(test_episodes=1)),),
        plan=PipelinePlan(required_phases=("test",),
                          required_resource_fields=("test_episodes",)),
    )
    assert assembled.record.test_seconds is not None
    assert assembled.record.training_seconds is None
    assert assembled.record.peak_rss_bytes is None
    assert assembled.record.gpu_seconds is None


def test_real_bandit_greedy_callable_can_run_inside_common_pipeline(context):
    import numpy as np
    from aether_v6.bandit_baselines import select_action

    alpha = np.array([2.0, 5.0, 3.0])
    beta = np.array([4.0, 2.0, 3.0])
    outputs, assembled = run_comparator_pipeline(
        method_id="bandit_greedy", context=context,
        phases=(
            PhaseCall("setup", lambda: (alpha, beta)),
            PhaseCall(
                "inference",
                lambda: select_action("greedy", alpha, beta, seed=context.algorithm_seed),
                lambda _action: PhaseMeasurement(
                    counts={"posterior_mc_draws": 0, "inference_actions": 1},
                    native_work_unit="greedy_posterior_mean_arm_evaluations",
                    native_work_count=len(alpha),
                    notes="Actual bandit_greedy select_action call; native work is arm mean evaluations.",
                ),
            ),
            PhaseCall("test", lambda: {"episodes": 6},
                      lambda out: PhaseMeasurement(test_episodes=out["episodes"])),
        ),
        plan=PipelinePlan(
            required_phases=("setup", "inference", "test"),
            single_phase_count_fields=("test_episodes", "inference_actions",
                                       "posterior_mc_draws", "native_work_count"),
        ),
    )
    assert outputs[1] == int(np.argmax(alpha / (alpha + beta)))
    assert assembled.record.method_id == "bandit_greedy"
    assert assembled.record.native_work_unit == "greedy_posterior_mean_arm_evaluations"
    assert assembled.record.native_work_count == 3
    assert assembled.record.test_episodes == 6


def test_conditional_phase_is_omitted_after_early_stop(context):
    state = {"stopped": False, "calls": []}

    def infer():
        state["calls"].append("infer")
        state["stopped"] = True
        return "stop"

    phases = (
        PhaseCall("setup", lambda: state["calls"].append("setup")),
        PhaseCall("inference", infer,
                  lambda _out: PhaseMeasurement(counts={"inference_actions": 1})),
        PhaseCall("environment", lambda: state["calls"].append("environment"),
                  when=lambda: not state["stopped"]),
        PhaseCall("scoring", lambda: state["calls"].append("scoring")),
        PhaseCall("test", lambda: "episode", lambda _out: PhaseMeasurement(test_episodes=1)),
    )
    _, assembled = run_comparator_pipeline(
        method_id="toy", context=context, phases=phases,
        plan=PipelinePlan(
            required_phases=("setup", "inference", "scoring", "test"),
            required_resource_fields=("test_episodes",),
        ),
    )
    assert state["calls"] == ["setup", "infer", "scoring"]
    assert "environment" not in [phase.name for phase in assembled.phases]



def test_contract_bound_pipeline_records_and_checks_wallclock_method(context):
    import hashlib
    from aether_v6.comparator_eligibility_v714 import ComparatorEligibilitySpec
    from aether_v6.evaluation_contract_v719 import build_preregistration_contract

    digest = hashlib.sha256(b"world").hexdigest()
    context = ExecutionContext(
        condition_id=context.condition_id, budget_mode="equal_wallclock",
        test_seed_block=context.test_seed_block,
        test_seed_manifest_sha256=context.test_seed_manifest_sha256,
        evaluation_world_manifest_sha256=digest,
        hardware_fingerprint="cpu-test", software_fingerprint="env-test",
        algorithm_seed=context.algorithm_seed,
        wallclock_measurement_method="perf_counter",
    )
    specs = [
        ComparatorEligibilitySpec(
            method_id=method, objective_id="regret", evaluation_unit="episode",
            evaluation_world_manifest_sha256=digest, budget_mode="equal_wallclock",
            native_work_unit="toy_calls", hardware_fingerprint="cpu-test",
            wallclock_measurement_method="perf_counter",
        )
        for method in ("toy", "control")
    ]
    contract = build_preregistration_contract(contract_id="pipeline-contract", methods=specs)
    phases = (
        PhaseCall("setup", lambda: None),
        PhaseCall("inference", lambda: 2, lambda out: PhaseMeasurement(
            native_work_unit="toy_calls", native_work_count=out)),
        PhaseCall("test", lambda: 3, lambda out: PhaseMeasurement(test_episodes=out)),
    )
    _, assembled = run_comparator_pipeline(
        method_id="toy", context=context, phases=phases,
        plan=PipelinePlan(required_phases=("setup", "inference", "test")),
        evaluation_contract=contract,
    )
    assert assembled.record.wallclock_measurement_method == "perf_counter"


def test_contract_bound_pipeline_rejects_missing_or_wrong_clock_method(context):
    import hashlib
    from aether_v6.comparator_eligibility_v714 import ComparatorEligibilitySpec
    from aether_v6.evaluation_contract_v719 import build_preregistration_contract

    digest = hashlib.sha256(b"world").hexdigest()
    specs = [
        ComparatorEligibilitySpec(
            method_id=method, objective_id="regret", evaluation_unit="episode",
            evaluation_world_manifest_sha256=digest, budget_mode="equal_wallclock",
            native_work_unit="toy_calls", hardware_fingerprint="cpu-test",
            wallclock_measurement_method="perf_counter",
        )
        for method in ("toy", "control")
    ]
    contract = build_preregistration_contract(contract_id="pipeline-contract", methods=specs)
    phases = (
        PhaseCall("setup", lambda: None),
        PhaseCall("inference", lambda: 2, lambda out: PhaseMeasurement(
            native_work_unit="toy_calls", native_work_count=out)),
        PhaseCall("test", lambda: 3, lambda out: PhaseMeasurement(test_episodes=out)),
    )
    wrong_context = ExecutionContext(
        condition_id=context.condition_id, budget_mode="equal_wallclock",
        test_seed_block=context.test_seed_block,
        test_seed_manifest_sha256=context.test_seed_manifest_sha256,
        evaluation_world_manifest_sha256=digest,
        hardware_fingerprint="cpu-test", software_fingerprint="env-test",
        algorithm_seed=context.algorithm_seed,
        wallclock_measurement_method="time.time",
    )
    with pytest.raises(ValueError, match="wallclock_measurement_method"):
        run_comparator_pipeline(
            method_id="toy", context=wrong_context, phases=phases,
            plan=PipelinePlan(required_phases=("setup", "inference", "test")),
            evaluation_contract=contract,
        )
