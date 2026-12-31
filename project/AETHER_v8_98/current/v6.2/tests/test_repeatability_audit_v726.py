from dataclasses import replace
import pytest

from aether_v6.bmps_resource_accounting_v664 import ResourceRecord
from aether_v6.repeatability_audit_v726 import (
    compare_repeatability_runs, repeatability_signature,
)


def make_record(**kwargs):
    base = dict(
        method_id="toy", condition_id="condition-a", budget_mode="equal_wallclock",
        test_seed_block="heldout-1", test_seed_manifest_sha256="a" * 64,
        evaluation_world_manifest_sha256="b" * 64, algorithm_seed=17,
        hardware_fingerprint="cpu-test", software_fingerprint="python-test",
        wallclock_measurement_method="perf_counter",
        native_work_unit="toy_calls", native_work_count=12,
        inference_actions=12, test_episodes=20, end_to_end_wall_seconds=1.0,
        cpu_seconds=.5, peak_rss_bytes=1000,
    )
    base.update(kwargs)
    return ResourceRecord(**base).validate()


def test_repeatability_signature_matches_identical_artifacts():
    rec = make_record()
    result = compare_repeatability_runs(
        {"actions": [1, 0, 1], "score": 0.75}, rec,
        {"actions": [1, 0, 1], "score": 0.75}, rec,
    )
    assert result["status"] == "PASS"
    assert result["deterministic_match"]


def test_repeatability_signature_excludes_volatile_runtime_measurements():
    a = make_record(end_to_end_wall_seconds=1.0, cpu_seconds=.5, peak_rss_bytes=1000)
    b = make_record(end_to_end_wall_seconds=2.0, cpu_seconds=.9, peak_rss_bytes=2000)
    result = compare_repeatability_runs({"result": 1}, a, {"result": 1}, b)
    assert result["status"] == "PASS"
    assert result["volatile_timing_and_memory_excluded"]


def test_repeatability_detects_output_and_native_counter_changes():
    a = make_record()
    b = make_record(native_work_count=13, inference_actions=13)
    result = compare_repeatability_runs({"result": 1}, a, {"result": 2}, b)
    assert result["status"] == "MISMATCH"


def test_repeatability_detects_seed_identity_changes():
    a = make_record()
    b = make_record(algorithm_seed=18)
    result = compare_repeatability_runs({"result": 1}, a, {"result": 1}, b)
    assert result["status"] == "MISMATCH"
    assert result["identity_mismatches"] == ["algorithm_seed"]


def test_repeatability_rejects_missing_identity_fields():
    row = make_record().as_dict()
    row.pop("test_seed_manifest_sha256")
    with pytest.raises(ValueError, match="missing identity fields"):
        repeatability_signature({"result": 1}, row)


def test_repeatability_rejects_non_json_and_nonfinite_outputs():
    with pytest.raises(ValueError, match="canonical JSON"):
        repeatability_signature(object(), make_record())
    with pytest.raises(ValueError, match="canonical JSON"):
        repeatability_signature({"value": float("nan")}, make_record())



def test_repeatability_rejects_invalid_manifest_digest_and_seed():
    row = make_record().as_dict()
    row["test_seed_manifest_sha256"] = "not-a-digest"
    with pytest.raises(ValueError, match="lowercase SHA-256"):
        repeatability_signature({"result": 1}, row)
    row = make_record().as_dict()
    row["algorithm_seed"] = True
    with pytest.raises(ValueError, match="algorithm_seed"):
        repeatability_signature({"result": 1}, row)



def test_repeatability_detects_wallclock_measurement_method_changes():
    a = make_record(wallclock_measurement_method="perf_counter")
    b = make_record(wallclock_measurement_method="time.time")
    result = compare_repeatability_runs({"result": 1}, a, {"result": 1}, b)
    assert result["status"] == "MISMATCH"
    assert result["identity_mismatches"] == ["wallclock_measurement_method"]
