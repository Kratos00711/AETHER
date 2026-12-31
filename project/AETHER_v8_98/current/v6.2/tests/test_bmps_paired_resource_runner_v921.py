import pytest

from aether_v6.bmps_paired_resource_runner_v921 import run_paired_development_episode_instrumented
from aether_v6.bmps_resource_accounting_v664 import ResourceRecord


def test_instrumented_runner_preserves_pairing_and_emits_valid_resource_vectors():
    out = run_paired_development_episode_instrumented(
        921, arms=2, horizon=5, cost=0.01, mc_samples=256, aether_mc_samples=256
    )
    assert out["shared_world"] is True
    assert out["shared_per_arm_potential_outcomes"] is True
    assert out["classification"] == "development_pairing_smoke_not_confirmatory"
    assert set(out["resource_records"]) == {
        "bmps_multi_episode", "aether_one_step_evpi_candidate_v919"
    }
    for record in out["resource_records"].values():
        assert ResourceRecord(**record).validate()
        assert record["setup_seconds"] >= 0
        assert record["inference_seconds"] >= 0
        assert record["environment_seconds"] >= 0
        assert record["scoring_seconds"] >= 0
        assert record["end_to_end_wall_seconds"] >= 0
        assert record["phase_event_trace_sha256"]
        assert record["peak_rss_bytes"] is None
        assert record["gpu_seconds"] is None
        assert record["native_work_count"] is None
        assert "shared-pair" in record["notes"]


def test_instrumented_runner_rejects_invalid_mc_precision():
    with pytest.raises(ValueError, match="mc_samples"):
        run_paired_development_episode_instrumented(1, mc_samples=32)


def test_instrumented_runner_rejects_invalid_seed():
    with pytest.raises(ValueError, match="seed"):
        run_paired_development_episode_instrumented(True)
