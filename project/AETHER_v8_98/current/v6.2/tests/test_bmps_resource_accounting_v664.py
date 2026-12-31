import pytest
from aether_v6.bmps_resource_accounting_v664 import (
    ResourceRecord, ResourceCaps, audit_matched_comparison, source_protocol_facts,
)


def record(method, **kwargs):
    base = dict(
        method_id=method, condition_id="k2_cost_unknown", budget_mode="equal_wallclock",
        test_seed_block="test-seeds-v1", test_seed_manifest_sha256="a" * 64,
        evaluation_world_manifest_sha256="b" * 64, hardware_fingerprint="cpu-model-x",
        software_fingerprint="env-lock-sha", test_episodes=2000,
        end_to_end_wall_seconds=20.0, cpu_seconds=18.0, peak_rss_bytes=100_000_000,
        inference_actions=1000, native_work_unit="metalevel_actions", native_work_count=1000,
        training_env_steps=0, training_episodes=0,
        candidate_validation_episodes=0, posterior_mc_draws=0,
        gp_objective_evaluations=0, dp_states_expanded=0,
        setup_seconds=0.0, training_seconds=0.0, tuning_seconds=0.0, inference_seconds=10.0,
        environment_seconds=5.0, scoring_seconds=2.0, logging_seconds=1.0,
        gpu_seconds=0.0, peak_gpu_memory_bytes=0,
        cpu_measurement_method="rusage_direct_child_cpu",
        rss_measurement_method="psutil_sampled_process_tree_sum",
        gpu_measurement_method="not_requested",
    )
    base.update(kwargs)
    return ResourceRecord(**base)


def test_equal_wallclock_panel_is_eligible_with_complete_vectors():
    caps = ResourceCaps(end_to_end_wall_seconds=40.0, peak_rss_bytes=200_000_000,
                       inference_actions=2000, training_env_steps=10_000_000)
    result = audit_matched_comparison(
        [record("bmps"), record("dqn", training_env_steps=5_000_000, training_seconds=8.0,
                                end_to_end_wall_seconds=35.0, cpu_seconds=32.0,
                                inference_seconds=12.0, environment_seconds=8.0,
                                scoring_seconds=2.0, logging_seconds=1.0)],
        required_fields=["training_env_steps", "test_episodes", "end_to_end_wall_seconds",
                         "cpu_seconds", "peak_rss_bytes", "inference_actions"], caps=caps)
    assert result["eligible"] is True
    assert result["status"] == "ELIGIBLE_FOR_REVIEW"


def test_missing_measurement_blocks_eligibility_not_assumed_zero():
    r = record("bmps", posterior_mc_draws=None)
    result = audit_matched_comparison(
        [r, record("dqn")], required_fields=["posterior_mc_draws", "test_episodes"],
        caps=ResourceCaps(end_to_end_wall_seconds=30.0))
    assert not result["eligible"]
    assert result["missing_measurements"]["bmps"] == ["posterior_mc_draws"]


def test_seed_hardware_and_test_episode_parity_are_required():
    with pytest.raises(ValueError, match="test_seed_block"):
        audit_matched_comparison(
            [record("a"), record("b", test_seed_block="other")],
            required_fields=["test_episodes"], caps=ResourceCaps(end_to_end_wall_seconds=30.0))
    with pytest.raises(ValueError, match="hardware_fingerprint"):
        audit_matched_comparison(
            [record("a"), record("b", hardware_fingerprint="different")],
            required_fields=["test_episodes"], caps=ResourceCaps(end_to_end_wall_seconds=30.0))
    with pytest.raises(ValueError, match="test_episodes"):
        audit_matched_comparison(
            [record("a"), record("b", test_episodes=1000)],
            required_fields=["test_episodes"], caps=ResourceCaps(end_to_end_wall_seconds=30.0))


def test_budget_mode_requires_its_matching_shared_cap():
    with pytest.raises(ValueError, match="equal_wallclock requires"):
        audit_matched_comparison(
            [record("a"), record("b")], required_fields=["test_episodes"],
            caps=ResourceCaps(inference_actions=2000))
    with pytest.raises(ValueError, match="equal_simulation requires"):
        audit_matched_comparison(
            [record("a", budget_mode="equal_simulation"),
             record("b", budget_mode="equal_simulation")],
            required_fields=["test_episodes"], caps=ResourceCaps(end_to_end_wall_seconds=30.0))


def test_capped_but_unmeasured_resource_dimension_blocks_eligibility():
    result = audit_matched_comparison(
        [record("a", peak_rss_bytes=None), record("b")],
        required_fields=["test_episodes"],
        caps=ResourceCaps(end_to_end_wall_seconds=30.0, peak_rss_bytes=200_000_000))
    assert not result["eligible"]
    assert result["missing_measurements"]["a"] == ["peak_rss_bytes"]


def test_cap_violation_blocks_eligibility():
    result = audit_matched_comparison(
        [record("a", end_to_end_wall_seconds=31.0), record("b")],
        required_fields=["test_episodes", "end_to_end_wall_seconds"],
        caps=ResourceCaps(end_to_end_wall_seconds=30.0))
    assert not result["eligible"]
    assert result["cap_violations"]["a"]["end_to_end_wall_seconds"]["observed"] == 31.0


def test_invalid_resource_values_and_timing_are_rejected():
    with pytest.raises(ValueError, match="training_env_steps"):
        record("bad", training_env_steps=1.5).validate()
    with pytest.raises(ValueError, match="exceed"):
        record("bad", training_seconds=8, tuning_seconds=8, inference_seconds=8,
               environment_seconds=8, scoring_seconds=8, logging_seconds=8,
               end_to_end_wall_seconds=20).validate()


def test_source_facts_do_not_invent_cost_vector_or_dqn_details():
    facts = source_protocol_facts()
    assert facts["arms"] == [2, 3, 4, 5]
    assert facts["total_metalevel_actions"] == 25
    assert facts["dqn_training_env_steps"] == 5_000_000
    assert facts["exact_discrete_cost_vector_reported_in_main_text"] is False
    assert facts["dqn_architecture_optimizer_replay_schedule_specified"] is False
    assert facts["bmps_candidate_selection"]["per_candidate_interpretation_unambiguous"] is False


def test_duplicate_methods_rejected():
    with pytest.raises(ValueError, match="one aggregate record"):
        audit_matched_comparison(
            [record("a"), record("a")], required_fields=["test_episodes"],
            caps=ResourceCaps(end_to_end_wall_seconds=30.0))


def test_exact_seed_and_world_manifest_parity_required():
    with pytest.raises(ValueError, match="test_seed_manifest_sha256"):
        audit_matched_comparison(
            [record("a", test_seed_manifest_sha256=None), record("b")],
            required_fields=["test_episodes"], caps=ResourceCaps(end_to_end_wall_seconds=30.0))
    with pytest.raises(ValueError, match="evaluation_world_manifest_sha256"):
        audit_matched_comparison(
            [record("a", evaluation_world_manifest_sha256=None), record("b")],
            required_fields=["test_episodes"], caps=ResourceCaps(end_to_end_wall_seconds=30.0))
    with pytest.raises(ValueError, match="test_seed_manifest_sha256"):
        audit_matched_comparison(
            [record("a"), record("b", test_seed_manifest_sha256="c" * 64)],
            required_fields=["test_episodes"], caps=ResourceCaps(end_to_end_wall_seconds=30.0))


def test_equal_simulation_requires_same_declared_native_unit_and_shared_cap():
    a = record("a", budget_mode="equal_simulation", native_work_unit="voc_leaf_computations", native_work_count=12)
    b = record("b", budget_mode="equal_simulation", native_work_unit="bamcp_root_simulations", native_work_count=12)
    with pytest.raises(ValueError, match="native work units differ"):
        audit_matched_comparison([a, b], required_fields=["test_episodes"],
                                 caps=ResourceCaps(native_work_count=20))
    same_a = record("a", budget_mode="equal_simulation", native_work_unit="metalevel_actions", native_work_count=12)
    same_b = record("b", budget_mode="equal_simulation", native_work_unit="metalevel_actions", native_work_count=14)
    out = audit_matched_comparison([same_a, same_b], required_fields=["test_episodes"],
                                   caps=ResourceCaps(native_work_count=20))
    assert out["eligible"]
    assert out["native_work_units"] == {"a": "metalevel_actions", "b": "metalevel_actions"}


def test_native_unit_and_count_must_be_paired():
    with pytest.raises(ValueError, match="must be supplied together"):
        record("bad", native_work_unit="metalevel_actions", native_work_count=None).validate()


def test_known_adapter_cannot_relabel_voc_computations_as_simulations():
    with pytest.raises(ValueError, match="voc_static requires"):
        record("voc_static", native_work_unit="bamcp_root_simulations", native_work_count=10).validate()


def test_aggregate_phase_records_preserves_phase_times_and_requires_pipeline_wall():
    from aether_v6.bmps_resource_accounting_v664 import aggregate_phase_records
    base = record("toy", budget_mode="equal_wallclock", native_work_unit="toy_ops",
                  native_work_count=2, test_episodes=None, setup_seconds=.2, training_seconds=None,
                  tuning_seconds=None, inference_seconds=None, environment_seconds=None,
                  scoring_seconds=None, validation_seconds=None, test_seconds=None, logging_seconds=None, end_to_end_wall_seconds=.5,
                  cpu_seconds=.1, peak_rss_bytes=100)
    train = record("toy", budget_mode="equal_wallclock", native_work_unit="toy_ops",
                   native_work_count=3, test_episodes=None, setup_seconds=None, training_seconds=.7,
                   tuning_seconds=None, inference_seconds=None, environment_seconds=None,
                   scoring_seconds=None, validation_seconds=None, test_seconds=None, logging_seconds=None, end_to_end_wall_seconds=1.0,
                   cpu_seconds=.2, peak_rss_bytes=150)
    test = record("toy", budget_mode="equal_wallclock", native_work_unit="toy_ops",
                  native_work_count=4, test_episodes=10, setup_seconds=None, training_seconds=None,
                  tuning_seconds=None, inference_seconds=None, environment_seconds=None,
                  scoring_seconds=None, validation_seconds=None, test_seconds=.4, logging_seconds=None,
                  end_to_end_wall_seconds=.6, cpu_seconds=.15, peak_rss_bytes=120)
    out = aggregate_phase_records([base, train, test], pipeline_wall_seconds=2.0,
                                  additive_count_fields=["native_work_count"],
                                  single_phase_count_fields=["test_episodes"])
    assert out.setup_seconds == pytest.approx(.2)
    assert out.training_seconds == pytest.approx(.7)
    assert out.test_seconds == pytest.approx(.4)
    assert out.inference_seconds is None
    assert out.end_to_end_wall_seconds == 2.0
    assert out.native_work_count == 9
    assert out.test_episodes == 10
    assert out.cpu_seconds == pytest.approx(.45)
    assert out.peak_rss_bytes == 150
    assert "independently measured" in out.notes


def test_aggregate_phase_records_rejects_mismatched_identity_and_missing_additive_counts():
    from aether_v6.bmps_resource_accounting_v664 import aggregate_phase_records
    a = record("toy", budget_mode="equal_wallclock", native_work_unit="toy_ops",
               native_work_count=2, setup_seconds=.1, training_seconds=None, tuning_seconds=None,
               inference_seconds=None, environment_seconds=None, scoring_seconds=None, validation_seconds=None, test_seconds=None, logging_seconds=None,
               end_to_end_wall_seconds=.2)
    b = record("toy", budget_mode="equal_wallclock", native_work_unit=None,
               native_work_count=None, setup_seconds=None, training_seconds=.1, tuning_seconds=None,
               inference_seconds=None, environment_seconds=None, scoring_seconds=None, validation_seconds=None, test_seconds=None, logging_seconds=None,
               end_to_end_wall_seconds=.2, test_seed_block="different")
    with pytest.raises(ValueError,match="test_seed_block"):
        aggregate_phase_records([a,b],pipeline_wall_seconds=1.0)
    a2 = record("toy", budget_mode="equal_wallclock", setup_seconds=.1, training_seconds=None,
                tuning_seconds=None, inference_seconds=None, environment_seconds=None,
                scoring_seconds=None, validation_seconds=None, test_seconds=None, logging_seconds=None, posterior_mc_draws=12,
                end_to_end_wall_seconds=.2)
    b2 = record("toy", budget_mode="equal_wallclock", setup_seconds=None, training_seconds=.1,
                tuning_seconds=None, inference_seconds=None, environment_seconds=None,
                scoring_seconds=None, validation_seconds=None, test_seconds=None, logging_seconds=None, posterior_mc_draws=None,
                end_to_end_wall_seconds=.2)
    with pytest.raises(ValueError,match="every phase record"):
        aggregate_phase_records([a2,b2],pipeline_wall_seconds=1.0,
                                additive_count_fields=["posterior_mc_draws"])


def test_resource_record_validation_and_test_phase_fields_are_distinct():
    r = record("toy", budget_mode="equal_wallclock", setup_seconds=0, training_seconds=0,
               tuning_seconds=0, inference_seconds=0, environment_seconds=0, scoring_seconds=0,
               logging_seconds=0, validation_seconds=.2, test_seconds=.3,
               end_to_end_wall_seconds=.5).validate()
    assert r.validation_seconds == .2 and r.test_seconds == .3
    with pytest.raises(ValueError,match="phase timing components exceed"):
        record("toy", budget_mode="equal_wallclock", validation_seconds=.4,
               test_seconds=.3, end_to_end_wall_seconds=.5).validate()


def test_cpu_rss_measurement_scope_mismatch_blocks_comparison():
    a = record("a")
    b = record("b", rss_measurement_method="resource_ru_maxrss_direct_child")
    with pytest.raises(ValueError, match="different rss_measurement_method"):
        audit_matched_comparison(
            [a, b], required_fields=["test_episodes", "peak_rss_bytes"],
            caps=ResourceCaps(end_to_end_wall_seconds=30.0))


def test_cpu_rss_comparison_requires_explicit_measurement_provenance():
    a = record("a", cpu_measurement_method=None)
    with pytest.raises(ValueError, match="cpu_measurement_method is required"):
        audit_matched_comparison(
            [a, record("b")], required_fields=["test_episodes", "cpu_seconds"],
            caps=ResourceCaps(end_to_end_wall_seconds=30.0))


def test_gpu_memory_comparison_requires_matching_measurement_provenance():
    a = record("a")
    b = record("b", gpu_measurement_method="nvml_sampled_matching_processes")
    with pytest.raises(ValueError, match="different gpu_measurement_method"):
        audit_matched_comparison(
            [a, b], required_fields=["test_episodes", "peak_gpu_memory_bytes"],
            caps=ResourceCaps(end_to_end_wall_seconds=30.0))



def test_expected_method_roster_requires_exact_registered_panel():
    records = [record("bmps"), record("dqn")]
    out = audit_matched_comparison(
        records,
        required_fields=["test_episodes"],
        caps=ResourceCaps(end_to_end_wall_seconds=30.0),
        expected_method_ids=["bmps", "dqn"],
    )
    assert out["eligible"]
    assert out["roster_complete"] is True
    assert out["expected_methods"] == ["bmps", "dqn"]


@pytest.mark.parametrize("expected", [
    ["bmps", "dqn", "bamcp"],
    ["bmps"],
    ["bmps", "bmps"],
    [],
])
def test_expected_method_roster_rejects_missing_or_invalid_panel(expected):
    with pytest.raises(ValueError, match="method roster mismatch|unique|non-empty"):
        audit_matched_comparison(
            [record("bmps"), record("dqn")],
            required_fields=["test_episodes"],
            caps=ResourceCaps(end_to_end_wall_seconds=30.0),
            expected_method_ids=expected,
        )


def test_expected_method_roster_rejects_unexpected_method():
    with pytest.raises(ValueError, match="method roster mismatch"):
        audit_matched_comparison(
            [record("bmps"), record("dqn"), record("extra")],
            required_fields=["test_episodes"],
            caps=ResourceCaps(end_to_end_wall_seconds=30.0),
            expected_method_ids=["bmps", "dqn"],
        )


@pytest.mark.parametrize("minimum", [True, 1, -1, 2.5])
def test_minimum_methods_must_be_a_valid_integer_at_least_two(minimum):
    with pytest.raises(ValueError, match="minimum_methods"):
        audit_matched_comparison(
            [record("bmps"), record("dqn")],
            required_fields=["test_episodes"],
            caps=ResourceCaps(end_to_end_wall_seconds=30.0),
            minimum_methods=minimum,
        )
