import pytest

from aether_v6.bmps_resource_accounting_v664 import ResourceRecord
from aether_v6.pipeline_assembly_v678 import PipelinePhase, assemble_pipeline_record


def _record(phase, seconds, **updates):
    base = dict(
        method_id="toy_comparator", condition_id="condition-a", budget_mode="equal_wallclock",
        test_seed_block="test-v1", test_seed_manifest_sha256="a" * 64,
        evaluation_world_manifest_sha256="b" * 64, hardware_fingerprint="cpu-x",
        software_fingerprint="lock-y", algorithm_seed=11,
        end_to_end_wall_seconds=seconds, test_episodes=None,
        native_work_unit=None, native_work_count=None,
        inference_actions=None, setup_seconds=None, training_seconds=None,
        tuning_seconds=None, inference_seconds=None, environment_seconds=None,
        scoring_seconds=None, validation_seconds=None, test_seconds=None, logging_seconds=None,
    )
    base[{"setup":"setup_seconds", "training":"training_seconds", "tuning":"tuning_seconds",
          "inference":"inference_seconds", "environment":"environment_seconds",
          "scoring":"scoring_seconds", "validation":"validation_seconds",
          "test":"test_seconds", "logging":"logging_seconds"}[phase]] = seconds
    base.update(updates)
    if base.get("native_work_count") is not None:
        base["native_work_unit"] = "toy_native_ops"
    return ResourceRecord(**base).validate()


def _valid_phases():
    return [
        PipelinePhase("setup", _record("setup", 1.0), 0.0, 1.0),
        PipelinePhase("inference", _record("inference", 2.0, native_work_count=50, inference_actions=50), 1.0, 3.0),
        PipelinePhase("test", _record("test", 1.0, test_episodes=20), 3.0, 4.0),
    ]


def test_assembles_complete_sequential_pipeline_and_preserves_unallocated_wall():
    out = assemble_pipeline_record(
        _valid_phases(), pipeline_wall_seconds=5.0,
        required_phases=("setup", "inference", "test"),
        single_phase_count_fields=("test_episodes", "native_work_count", "inference_actions"),
    )
    assert out.record.end_to_end_wall_seconds == 5.0
    assert out.record.setup_seconds == 1.0
    assert out.record.inference_seconds == 2.0
    assert out.record.test_seconds == 1.0
    assert out.record.test_episodes == 20
    assert out.record.native_work_count == 50
    assert out.unallocated_wall_seconds == pytest.approx(1.0)


def test_missing_required_phase_fails_closed():
    with pytest.raises(ValueError, match="missing required phases"):
        assemble_pipeline_record(_valid_phases()[:2], pipeline_wall_seconds=4.0,
                                 required_phases=("setup", "inference", "test"),
                                 single_phase_count_fields=("native_work_count", "inference_actions"))


def test_overlapping_phases_rejected_instead_of_double_counted():
    phases = _valid_phases()
    overlap = [phases[0], PipelinePhase("inference", phases[1].record, 0.5, 2.5), phases[2]]
    with pytest.raises(ValueError, match="overlapping/concurrent"):
        assemble_pipeline_record(overlap, pipeline_wall_seconds=5.0,
                                 required_phases=("setup", "inference", "test"),
                                 single_phase_count_fields=("test_episodes", "native_work_count", "inference_actions"))


def test_phase_interval_must_match_measured_phase_duration():
    phase = PipelinePhase("setup", _record("setup", 1.0), 0.0, 1.5)
    with pytest.raises(ValueError, match="disagrees with recorded duration"):
        assemble_pipeline_record([phase], pipeline_wall_seconds=2.0, required_phases=("setup",))


def test_pipeline_wall_must_cover_all_phase_intervals():
    with pytest.raises(ValueError, match="extends beyond pipeline wall"):
        assemble_pipeline_record(_valid_phases(), pipeline_wall_seconds=3.5,
                                 required_phases=("setup", "inference", "test"),
                                 single_phase_count_fields=("test_episodes", "native_work_count", "inference_actions"))


def test_missing_manifest_provenance_blocks_complete_pipeline():
    bad = _record("test", 1.0, test_episodes=20, test_seed_manifest_sha256=None)
    with pytest.raises(ValueError, match="requires provenance field test_seed_manifest_sha256"):
        assemble_pipeline_record([PipelinePhase("test", bad, 0.0, 1.0)],
                                 pipeline_wall_seconds=1.2, required_phases=("test",))


def test_required_resource_fields_are_enforced():
    with pytest.raises(ValueError, match="missing required resource measurements"):
        assemble_pipeline_record(_valid_phases(), pipeline_wall_seconds=5.0,
                                 required_phases=("setup", "inference", "test"),
                                 single_phase_count_fields=("test_episodes", "native_work_count", "inference_actions"),
                                 required_resource_fields=("test_episodes", "cpu_seconds"))


def test_pipeline_rejects_phase_identity_mismatch():
    phases = _valid_phases()
    wrong = _record("test", 1.0, test_episodes=20, algorithm_seed=12)
    phases[-1] = PipelinePhase("test", wrong, 3.0, 4.0)
    with pytest.raises(ValueError, match="disagree on algorithm_seed"):
        assemble_pipeline_record(phases, pipeline_wall_seconds=5.0,
                                 required_phases=("setup", "inference", "test"),
                                 single_phase_count_fields=("test_episodes", "native_work_count", "inference_actions"))


def test_pipeline_recorder_measures_real_sequential_phase_calls():
    from aether_v6.baseline_instrumentation_v668 import ExecutionContext
    from aether_v6.pipeline_assembly_v678 import PipelineRecorder
    ctx = ExecutionContext("condition-a", "equal_wallclock", "test-v1", "a" * 64,
                           "b" * 64, "cpu-x", "lock-y", 11)
    recorder = PipelineRecorder(method_id="toy_comparator", context=ctx)
    assert recorder.run_phase("setup", lambda: "prepared") == "prepared"
    recorder.run_phase("inference", lambda: 42,
                       counts={"inference_actions": 50},
                       native_work_unit="toy_native_ops", native_work_count=50)
    recorder.run_phase("test", lambda: {"episodes": 20}, test_episodes=20)
    out = recorder.finish(required_phases=("setup", "inference", "test"),
                          single_phase_count_fields=("test_episodes", "native_work_count", "inference_actions"))
    assert out.record.test_episodes == 20
    assert out.record.native_work_count == 50
    assert out.record.end_to_end_wall_seconds >= sum(
        getattr(out.record, f) or 0 for f in
        ("setup_seconds", "inference_seconds", "test_seconds"))
    assert out.unallocated_wall_seconds >= 0


def test_pipeline_recorder_rejects_counter_field_alias_and_double_finish():
    from aether_v6.baseline_instrumentation_v668 import ExecutionContext
    from aether_v6.pipeline_assembly_v678 import PipelineRecorder
    ctx = ExecutionContext("condition-a", "equal_wallclock", "test-v1", "a" * 64,
                           "b" * 64, "cpu-x", "lock-y", 11)
    recorder = PipelineRecorder(method_id="toy_comparator", context=ctx)
    with pytest.raises(ValueError, match="invalid counts mapping"):
        recorder.run_phase("test", lambda: None, counts={"test_episodes": 2})
    recorder.run_phase("test", lambda: None, test_episodes=2)
    recorder.finish(required_phases=("test",), required_resource_fields=("test_episodes",))
    with pytest.raises(RuntimeError, match="only be finished once"):
        recorder.finish(required_phases=("test",))
